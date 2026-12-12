"""Focused validation and end-to-end OAuth/MCP protocol tests."""

from __future__ import annotations

import base64
import hashlib
import json
import os
import secrets
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import httpx
import pytest

MCP_DIR = Path(__file__).resolve().parent
REPO_ROOT = MCP_DIR.parent.parent
if str(MCP_DIR) not in sys.path:
    sys.path.insert(0, str(MCP_DIR))

os.environ.setdefault("MCP_PUBLIC_URL", "http://127.0.0.1:8000")
os.environ.setdefault("MCP_LOGIN_PASSPHRASE", "local-test-passphrase-which-is-at-least-24")

import server  # noqa: E402


def _pkce_pair() -> tuple[str, str]:
    verifier = secrets.token_urlsafe(32)
    digest = hashlib.sha256(verifier.encode("ascii")).digest()
    challenge = base64.urlsafe_b64encode(digest).rstrip(b"=").decode("ascii")
    return verifier, challenge


def _parse_mcp_response(resp: httpx.Response) -> dict:
    ctype = resp.headers.get("content-type", "")
    if "text/event-stream" in ctype:
        for line in resp.text.splitlines():
            if line.startswith("data:"):
                payload = line[5:].strip()
                if payload:
                    return json.loads(payload)
    return resp.json()


def test_public_projection_excludes_private_document_fields():
    projected = server._safe_public_payload(
        {
            "schema_version": "1.0.0",
            "project": "sre-dev-roadmap",
            "private_master_profile": "must not escape",
            "experience_summary": {"learning_stage": "Module 2"},
            "items": [{"id": "module-01", "status": "Needs Review", "notes": "safe", "internal": "private"}],
            "history": [{"private": "not included"}],
        }
    )
    assert "private_master_profile" not in projected
    assert "history" not in projected
    assert "internal" not in projected["items"][0]


def test_public_projection_rejects_sensitive_content():
    with pytest.raises(server.ProgressValidationError, match="privacy guard"):
        server._safe_public_payload(
            {
                "project": "sre-dev-roadmap",
                "items": [{"id": "module-01", "status": "In Progress", "notes": "contact me at user@example.org"}],
            }
        )


@pytest.mark.parametrize("item_id", ["unknown-item", "Module 01", "../module-01", "module-01;rm"])
def test_item_id_rejections(item_id):
    with pytest.raises(server.ProgressValidationError):
        server._validate_item_id(item_id, {"module-01"})


def test_valid_item_id_accepted_only_when_in_ledger():
    assert server._validate_item_id(" module-01 ", {"module-01"}) == "module-01"


@pytest.mark.parametrize("old", ["Not Started", "Blocked"])
def test_direct_completion_transitions_rejected(old):
    with pytest.raises(server.ProgressValidationError, match="Invalid transition"):
        server._check_transition(old, "Completed")


def test_allowed_transition_passes():
    server._check_transition("In Progress", "Completed")


def test_invalid_status_rejected():
    with pytest.raises(server.ProgressValidationError, match="allowed"):
        server._check_transition("In Progress", "Maybe")


def test_notes_reject_secrets_and_private_data():
    with pytest.raises(server.ProgressValidationError, match="privacy policy"):
        server._validate_notes("Token github_pat_" + "A" * 36)
    with pytest.raises(server.ProgressValidationError, match="privacy policy"):
        server._validate_notes("A note mentioning C:\\Users\\youssef\\file")


def test_evidence_requires_public_https():
    with pytest.raises(server.ProgressValidationError, match="HTTPS"):
        server._validate_evidence_url("http://example.org/proof")
    with pytest.raises(server.ProgressValidationError, match="localhost"):
        server._validate_evidence_url("https://localhost/proof")


def test_base_url_auto_detection(monkeypatch):
    monkeypatch.delenv("MCP_PUBLIC_URL", raising=False)
    monkeypatch.setenv("RENDER_EXTERNAL_URL", "https://sre-mcp.onrender.com/")
    assert server._resolve_base_url() == "https://sre-mcp.onrender.com"
    monkeypatch.delenv("RENDER_EXTERNAL_URL", raising=False)
    monkeypatch.setenv("RAILWAY_PUBLIC_DOMAIN", "sre-mcp.up.railway.app")
    assert server._resolve_base_url() == "https://sre-mcp.up.railway.app"


@pytest.mark.asyncio
async def test_full_oauth_pkce_and_mcp_roundtrip(monkeypatch):
    ledger_doc = json.loads((REPO_ROOT / "static" / "data" / "progress.json").read_text(encoding="utf-8"))
    monkeypatch.setattr(server.settings, "github_token", "dummy-runtime-token-never-used-externally")

    async def fake_get_progress(_client):
        return server._safe_public_payload(ledger_doc)

    dispatched_payloads: list[dict] = []

    class FakeAsyncClient:
        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc, tb):
            return False

        async def get(self, url, **kwargs):
            if "actions/workflows" in url:
                return httpx.Response(
                    200,
                    json={
                        "workflow_runs": [
                            {
                                "id": 99999999,
                                "status": "completed",
                                "conclusion": "success",
                                "html_url": "https://github.com/yossefbelal1/sre-dev-roadmap/actions/runs/99999999",
                                "created_at": "2026-12-12T04:00:00Z",
                                "updated_at": "2026-12-12T04:01:00Z",
                            }
                        ]
                    },
                )
            return httpx.Response(200, json=ledger_doc)

        async def post(self, url, **kwargs):
            dispatched_payloads.append(kwargs.get("json", {}))
            return httpx.Response(204)

    monkeypatch.setattr(server, "_get_progress", fake_get_progress)
    monkeypatch.setattr(server, "_http_client", lambda: FakeAsyncClient())

    async with server.app.router.lifespan_context(server.app):
        transport = httpx.ASGITransport(app=server.app)
        async with httpx.AsyncClient(transport=transport, base_url="http://127.0.0.1:8000") as client:
            health = await client.get("/healthz")
            assert health.status_code == 200
            assert health.json()["status"] == "ok"

            as_meta = await client.get("/.well-known/oauth-authorization-server")
            assert as_meta.status_code == 200
            assert "registration_endpoint" in as_meta.json()

            pr_meta = await client.get("/.well-known/oauth-protected-resource/mcp")
            assert pr_meta.status_code == 200

            unauth = await client.post("/mcp", json={"jsonrpc": "2.0", "id": 1, "method": "initialize"})
            assert unauth.status_code == 401
            assert "resource_metadata=" in unauth.headers.get("www-authenticate", "")

            # Dynamic client registration
            reg = await client.post(
                "/register",
                json={
                    "client_name": "ChatGPT Test Client",
                    "redirect_uris": ["https://chatgpt.com/connector_platform_oauth_redirect"],
                    "grant_types": ["authorization_code", "refresh_token"],
                    "response_types": ["code"],
                    "token_endpoint_auth_method": "none",
                },
            )
            assert reg.status_code == 201
            client_id = reg.json()["client_id"]

            verifier, challenge = _pkce_pair()
            auth_start = await client.get(
                "/authorize",
                params={
                    "client_id": client_id,
                    "redirect_uri": "https://chatgpt.com/connector_platform_oauth_redirect",
                    "response_type": "code",
                    "code_challenge": challenge,
                    "code_challenge_method": "S256",
                    "state": "xyz-state",
                    "resource": "http://127.0.0.1:8000/mcp",
                },
                follow_redirects=False,
            )
            assert auth_start.status_code == 302
            oauth_loc = auth_start.headers["location"]
            form_state = parse_qs(urlsplit(oauth_loc).query)["state"][0]

            # Cross-origin form POST blocked by CSRF origin guard
            bad_origin = await client.post(
                "/oauth/authorize",
                headers={"Origin": "https://chatgpt.com"},
                data={"state": form_state, "passphrase": os.environ["MCP_LOGIN_PASSPHRASE"]},
                follow_redirects=False,
            )
            assert bad_origin.status_code == 403

            # Wrong passphrase rejected
            bad_pass = await client.post(
                "/oauth/authorize",
                headers={"Origin": "http://127.0.0.1:8000"},
                data={"state": form_state, "passphrase": "wrong-passphrase-invalid"},
                follow_redirects=False,
            )
            assert bad_pass.status_code == 401

            # Retry authorize cleanly with valid passphrase
            auth_start2 = await client.get(
                "/authorize",
                params={
                    "client_id": client_id,
                    "redirect_uri": "https://chatgpt.com/connector_platform_oauth_redirect",
                    "response_type": "code",
                    "code_challenge": challenge,
                    "code_challenge_method": "S256",
                    "state": "xyz-state",
                    "resource": "http://127.0.0.1:8000/mcp",
                },
                follow_redirects=False,
            )
            form_state2 = parse_qs(urlsplit(auth_start2.headers["location"]).query)["state"][0]
            consent_ok = await client.post(
                "/oauth/authorize",
                headers={"Origin": "http://127.0.0.1:8000"},
                data={"state": form_state2, "passphrase": os.environ["MCP_LOGIN_PASSPHRASE"]},
                follow_redirects=False,
            )
            assert consent_ok.status_code == 302
            code = parse_qs(urlsplit(consent_ok.headers["location"]).query)["code"][0]

            tok_resp = await client.post(
                "/token",
                data={
                    "grant_type": "authorization_code",
                    "code": code,
                    "redirect_uri": "https://chatgpt.com/connector_platform_oauth_redirect",
                    "client_id": client_id,
                    "code_verifier": verifier,
                    "resource": "http://127.0.0.1:8000/mcp",
                },
            )
            assert tok_resp.status_code == 200
            tokens = tok_resp.json()
            access_token = tokens["access_token"]
            refresh_token = tokens["refresh_token"]

            # Refresh rotation
            ref_resp = await client.post(
                "/token",
                data={
                    "grant_type": "refresh_token",
                    "refresh_token": refresh_token,
                    "client_id": client_id,
                },
            )
            assert ref_resp.status_code == 200
            access_token = ref_resp.json()["access_token"]

            mcp_headers = {
                "Authorization": f"Bearer {access_token}",
                "Accept": "application/json, text/event-stream",
                "Origin": "https://chatgpt.com",
            }
            init_resp = await client.post(
                "/mcp",
                headers=mcp_headers,
                json={
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "initialize",
                    "params": {
                        "protocolVersion": "2025-03-26",
                        "capabilities": {},
                        "clientInfo": {"name": "pytest", "version": "1.0"},
                    },
                },
            )
            assert init_resp.status_code == 200
            assert "result" in _parse_mcp_response(init_resp)

            await client.post(
                "/mcp",
                headers=mcp_headers,
                json={"jsonrpc": "2.0", "method": "notifications/initialized"},
            )

            tools_resp = await client.post(
                "/mcp",
                headers=mcp_headers,
                json={"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
            )
            assert tools_resp.status_code == 200
            tool_names = {t["name"] for t in _parse_mcp_response(tools_resp)["result"]["tools"]}
            assert tool_names == {"get_current_progress", "update_progress", "get_workflow_status"}

            read_resp = await client.post(
                "/mcp",
                headers=mcp_headers,
                json={"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "get_current_progress", "arguments": {}}},
            )
            assert read_resp.status_code == 200
            read_data = _parse_mcp_response(read_resp)["result"]["structuredContent"]["progress"]
            assert len(read_data["items"]) == 31

            dry_resp = await client.post(
                "/mcp",
                headers=mcp_headers,
                json={
                    "jsonrpc": "2.0",
                    "id": 4,
                    "method": "tools/call",
                    "params": {
                        "name": "update_progress",
                        "arguments": {
                            "item_id": "module-01",
                            "status": "In Progress",
                            "notes": "Dry run MCP round-trip verification.",
                            "dry_run": True,
                        },
                    },
                },
            )
            assert dry_resp.status_code == 200
            dry_out = _parse_mcp_response(dry_resp)["result"]["structuredContent"]
            assert dry_out["accepted"] is True
            assert dry_out["dry_run"] is True
            assert dispatched_payloads[0]["inputs"]["dry_run"] is True

            status_resp = await client.post(
                "/mcp",
                headers=mcp_headers,
                json={"jsonrpc": "2.0", "id": 5, "method": "tools/call", "params": {"name": "get_workflow_status", "arguments": {"limit": 3}}},
            )
            assert status_resp.status_code == 200
            runs_out = _parse_mcp_response(status_resp)["result"]["structuredContent"]["workflow_runs"]
            assert runs_out[0]["conclusion"] == "success"
