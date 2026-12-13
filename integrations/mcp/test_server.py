"""Focused validation and end-to-end OAuth/MCP protocol tests."""

from __future__ import annotations

import base64
import hashlib
import json
import os
import secrets
import sys
import time
from datetime import datetime, timedelta, timezone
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

import server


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


def test_public_projection_preserves_canonical_fields_and_excludes_private_fields():
    projected = server._safe_public_payload(
        {
            "schema_version": "1.1.0",
            "project": "sre-dev-roadmap",
            "private_master_profile": "must not escape",
            "completion_manifest": {"modules": {}},
            "experience_summary": {"learning_stage": "Module 2"},
            "items": [
                {
                    "id": "sec-2-1",
                    "category": "section",
                    "title": "2.1 Python Fundamentals",
                    "track": "Track A: Original Roadmap",
                    "experience_scope": "learning",
                    "applicable": True,
                    "status": "Reviewed",
                    "study_stages": {"studied": True, "quiz_completed": True, "reviewed": True},
                    "subtopic_coverage": {"checked": 14, "total": 14},
                    "assessment_metadata": {
                        "section_id": "2.1",
                        "question_count": 18,
                        "topic_coverage": {"covered": 14, "total": 14},
                        "score": 94,
                        "critical_gaps": [],
                        "remediation_status": "none",
                        "assessment_date": "2026-12-12",
                    },
                    "evidence_urls": [],
                    "governance_note": {"status": "Needs Review", "note": "Keep fork=false note visible."},
                    "completion_date": None,
                    "notes": "safe",
                    "last_updated": "2026-12-12",
                    "internal": "private",
                }
            ],
            "history": [{"private": "not included"}],
        }
    )
    assert "private_master_profile" not in projected
    assert "history" not in projected
    assert "completion_manifest" not in projected
    item = projected["items"][0]
    assert "internal" not in item
    assert item["applicable"] is True
    assert item["study_stages"] == {"studied": True, "quiz_completed": True, "reviewed": True}
    assert item["subtopic_coverage"] == {"checked": 14, "total": 14}
    assert item["assessment_metadata"]["score"] == 94
    assert item["governance_note"] == {"status": "Needs Review", "note": "Keep fork=false note visible."}


def test_public_projection_rejects_sensitive_content_in_new_fields():
    with pytest.raises(server.ProgressValidationError, match="privacy guard"):
        server._safe_public_payload(
            {
                "project": "sre-dev-roadmap",
                "items": [
                    {
                        "id": "hivebox-phase-1",
                        "status": "Completed",
                        "governance_note": {"status": "Needs Review", "note": "See master-profile for details"},
                    }
                ],
            }
        )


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


CANONICAL_STATUSES = (
    "Not Started",
    "In Progress",
    "Studied",
    "Quiz Completed",
    "Reviewed",
    "Needs Review",
    "Completed",
    "Blocked",
)


def test_allowed_statuses_match_all_eight_canonical_states():
    assert server.ALLOWED_STATUSES == set(CANONICAL_STATUSES)


@pytest.mark.parametrize("status", CANONICAL_STATUSES)
def test_all_eight_canonical_statuses_accepted_for_non_module_item(status):
    server._check_transition("In Progress", status, category="section", applicable=True)


def test_blocked_to_completed_transition_rejected():
    with pytest.raises(server.ProgressValidationError, match="Blocked -> Completed"):
        server._check_transition("Blocked", "Completed", category="quiz", applicable=True)


@pytest.mark.parametrize("category", ["quiz", "interview", "lab", "section", "supporting"])
def test_not_started_to_completed_allowed_for_applicable_non_module_items(category):
    server._check_transition("Not Started", "Completed", category=category, applicable=True)


@pytest.mark.parametrize("old", ["Not Started", "In Progress", "Needs Review", "Reviewed"])
def test_direct_module_completion_rejected(old):
    with pytest.raises(server.ProgressValidationError, match="module"):
        server._check_transition(old, "Completed", category="module", applicable=True)


def test_not_applicable_item_transition_rejected():
    with pytest.raises(server.ProgressValidationError, match="Not Applicable"):
        server._check_transition("Not Started", "In Progress", category="section", applicable=False)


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
                run_ts = (datetime.now(timezone.utc) + timedelta(seconds=1)).strftime("%Y-%m-%dT%H:%M:%SZ")
                return httpx.Response(
                    200,
                    json={
                        "workflow_runs": [
                            {
                                "id": 99999999,
                                "status": "completed",
                                "conclusion": "success",
                                "html_url": "https://github.com/yossefbelal1/sre-dev-roadmap/actions/runs/99999999",
                                "created_at": run_ts,
                                "updated_at": run_ts,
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
            assert len(read_data["items"]) == len(ledger_doc["items"])

            progress_path = REPO_ROOT / "static" / "data" / "progress.json"
            progress_before = hashlib.sha256(progress_path.read_bytes()).hexdigest()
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
            assert dry_out["state"] == "succeeded"
            assert dry_out["workflow_run"]["id"] == 99999999
            assert dry_out["dry_run"] is True
            assert dispatched_payloads[0]["inputs"]["dry_run"] is True
            assert set(dispatched_payloads[0]["inputs"].keys()) == {
                "item_id",
                "status",
                "notes",
                "evidence_url",
                "confirm_completed",
                "dry_run",
            }
            assert "confirm_update" not in dispatched_payloads[0]["inputs"]
            assert hashlib.sha256(progress_path.read_bytes()).hexdigest() == progress_before

            status_resp = await client.post(
                "/mcp",
                headers=mcp_headers,
                json={"jsonrpc": "2.0", "id": 5, "method": "tools/call", "params": {"name": "get_workflow_status", "arguments": {"limit": 3}}},
            )
            assert status_resp.status_code == 200
            runs_out = _parse_mcp_response(status_resp)["result"]["structuredContent"]["workflow_runs"]
            assert runs_out[0]["conclusion"] == "success"


def test_evidence_urls_do_not_perform_outbound_requests_and_enforce_ssrf(monkeypatch):
    # URLs are validated without outbound requests, eliminating DNS-rebinding request races.
    monkeypatch.setattr(server.socket, "getaddrinfo", lambda *a, **k: [(None, None, None, None, ("8.8.8.8", 443))])
    assert server._validate_evidence_url("") == ""
    assert server._validate_evidence_url("   ") == ""
    for valid_url in (
        "https://github.com/example/repo",
        "https://raw.githubusercontent.com/example/repo/main/README.md",
        "https://yossefbelal1.github.io/sre-dev-roadmap/",
        "https://devopsroadmap.io/modules/module-01/",
    ):
        assert server._validate_evidence_url(valid_url) == valid_url

    for bad_url in (
        "http://github.com/example/repo",
        "https://user:pass@github.com/example/repo",
        "https://evil.example.com/example/repo",
        "https://github.com:8443/example/repo",
        "https://github.com/example/repo with spaces",
        "https://127.0.0.1/example/repo",
        "https://10.1.2.3/example/repo",
        "https://169.254.169.254/latest/meta-data",
        "https://[::1]/example/repo",
        "https://metadata.google.internal/",
        "file:///etc/passwd",
    ):
        with pytest.raises(server.ProgressValidationError):
            server._validate_evidence_url(bad_url)

    # DNS resolving to private/loopback IP must also be rejected even for an allowlisted hostname.
    monkeypatch.setattr(server.socket, "getaddrinfo", lambda *a, **k: [(None, None, None, None, ("10.0.0.5", 443))])
    with pytest.raises(server.ProgressValidationError, match="public IP"):
        server._validate_evidence_url("https://github.com/example/repo")

    # DNS failure must be rejected cleanly.
    def _fail_dns(*_args, **_kwargs):
        raise server.socket.gaierror("DNS lookup failed")

    monkeypatch.setattr(server.socket, "getaddrinfo", _fail_dns)
    with pytest.raises(server.ProgressValidationError, match="could not be resolved"):
        server._validate_evidence_url("https://github.com/example/repo")


def test_read_and_write_scopes_are_enforced_separately(monkeypatch):
    from types import SimpleNamespace

    monkeypatch.setattr(server, "get_access_token", lambda: SimpleNamespace(scopes=["roadmap:read"]))
    server._require_scope("roadmap:read")
    with pytest.raises(PermissionError, match="roadmap:write"):
        server._require_scope("roadmap:write")


@pytest.mark.asyncio
async def test_unauthorized_write_tool_call_fails_before_dispatch(monkeypatch):
    from types import SimpleNamespace

    monkeypatch.setattr(server, "get_access_token", lambda: SimpleNamespace(scopes=["roadmap:read"]))
    with pytest.raises(PermissionError, match="roadmap:write"):
        await server.update_progress(
            item_id="module-01",
            status="In Progress",
            notes="Unauthorized write test",
            dry_run=True,
        )


@pytest.mark.asyncio
async def test_github_get_retries_transient_errors_and_times_out(monkeypatch):
    monkeypatch.setattr(server.settings, "github_token", "dummy-test-token")
    responses = [httpx.Response(503), httpx.Response(200, json={"ok": True})]

    class FlakyClient:
        async def get(self, *_args, **_kwargs):
            return responses.pop(0)

    monkeypatch.setattr(server.asyncio, "sleep", lambda *_args: _no_wait())
    response = await server._retry_get(FlakyClient(), "https://api.github.com/test")
    assert response.status_code == 200

    class BrokenClient:
        async def get(self, *_args, **_kwargs):
            raise httpx.ConnectTimeout("test timeout")

    with pytest.raises(TimeoutError, match="retry limit"):
        await server._retry_get(BrokenClient(), "https://api.github.com/test")


@pytest.mark.asyncio
async def test_dispatch_timeout_is_reported_as_accepted_not_success(monkeypatch):
    from types import SimpleNamespace

    monkeypatch.setattr(server, "get_access_token", lambda: SimpleNamespace(scopes=["roadmap:write"]))
    monkeypatch.setattr(server.settings, "github_token", "dummy-test-token")
    monkeypatch.setattr(server.asyncio, "sleep", lambda *_args: _no_wait())
    monkeypatch.setattr(
        server,
        "_get_progress",
        lambda _client: _fake_progress_for_update(),
    )

    class DispatchThenTimeoutClient:
        async def __aenter__(self):
            return self

        async def __aexit__(self, *_args):
            return False

        async def post(self, *_args, **_kwargs):
            return httpx.Response(204)

        async def get(self, *_args, **_kwargs):
            raise httpx.ConnectTimeout("workflow lookup timeout")

    monkeypatch.setattr(server, "_http_client", lambda: DispatchThenTimeoutClient())
    result = await server.update_progress(
        item_id="module-01", status="In Progress", notes="timeout verification", dry_run=True
    )
    assert result.state == "dispatch_accepted"
    assert "not visible" in result.message or "timed out" in result.message


async def _fake_progress_for_update():
    return {"items": [{"id": "module-01", "status": "In Progress"}]}


async def _no_wait():
    return None


@pytest.mark.asyncio
async def test_oauth_refresh_rotation_expiry_and_revoke():
    from mcp.server.auth.provider import AuthorizationCode, OAuthClientInformationFull
    from pydantic import AnyUrl

    state = server.OAuthState()
    client = OAuthClientInformationFull(
        client_id="client-1",
        redirect_uris=[AnyUrl("https://chatgpt.com/callback")],
        grant_types=["authorization_code", "refresh_token"],
        response_types=["code"],
        token_endpoint_auth_method="none",
    )
    code = AuthorizationCode(
        code="code-1", client_id="client-1", scopes=["roadmap:read"],
        expires_at=time.time()+60, code_challenge="challenge", redirect_uri=AnyUrl("https://chatgpt.com/callback"),
        redirect_uri_provided_explicitly=True, resource="http://127.0.0.1:8000/mcp",
    )
    await state.register_client(client)
    token = await state.exchange_authorization_code(client, code)
    expired_access = await state.load_access_token(token.access_token)
    expired_access.expires_at = int(time.time()) - 1
    assert await state.load_access_token(token.access_token) is None
    code.expires_at = time.time() - 1
    state.codes[code.code] = code
    assert await state.load_authorization_code(client, code.code) is None
    old_refresh = token.refresh_token
    rotated = await state.exchange_refresh_token(client, await state.load_refresh_token(client, old_refresh), [])
    assert rotated.refresh_token != old_refresh
    assert await state.load_refresh_token(client, old_refresh) is None
    assert old_refresh not in state.refresh_access
    assert token.access_token not in state.access_refresh
    assert await state.load_access_token(rotated.access_token) is not None
    await state.revoke_token(await state.load_refresh_token(client, rotated.refresh_token))
    assert await state.load_refresh_token(client, rotated.refresh_token) is None
    assert await state.load_access_token(rotated.access_token) is None

    # Escalating refresh scopes beyond the original grant must fail.
    code2 = AuthorizationCode(
        code="code-2", client_id="client-1", scopes=["roadmap:read"],
        expires_at=time.time() + 60, code_challenge="challenge", redirect_uri=AnyUrl("https://chatgpt.com/callback"),
        redirect_uri_provided_explicitly=True, resource="http://127.0.0.1:8000/mcp",
    )
    token2 = await state.exchange_authorization_code(client, code2)
    with pytest.raises(ValueError, match="exceed"):
        await state.exchange_refresh_token(client, await state.load_refresh_token(client, token2.refresh_token), ["roadmap:write"])


@pytest.mark.asyncio
async def test_oauth_origin_guard_and_login_rate_limit():
    server.login_failures.clear()
    transport = httpx.ASGITransport(app=server.app)
    async with httpx.AsyncClient(transport=transport, base_url="http://127.0.0.1:8000") as client:
        blocked = await client.post(
            "/mcp",
            headers={"Origin": "https://evil.example.com"},
            json={"jsonrpc": "2.0", "id": 1, "method": "initialize"},
        )
        assert blocked.status_code == 403

        # Trigger 8 actual passphrase failures to hit 429 rate limit
        reg = await client.post(
            "/register",
            json={
                "client_name": "Rate Limit Test",
                "redirect_uris": ["https://chatgpt.com/connector_platform_oauth_redirect"],
                "grant_types": ["authorization_code", "refresh_token"],
                "response_types": ["code"],
                "token_endpoint_auth_method": "none",
            },
        )
        assert reg.status_code == 201
        cid = reg.json()["client_id"]
        _, challenge = _pkce_pair()
        for _ in range(8):
            auth = await client.get(
                "/authorize",
                params={
                    "client_id": cid,
                    "redirect_uri": "https://chatgpt.com/connector_platform_oauth_redirect",
                    "response_type": "code",
                    "code_challenge": challenge,
                    "code_challenge_method": "S256",
                    "state": "rl-state",
                },
                follow_redirects=False,
            )
            st = parse_qs(urlsplit(auth.headers["location"]).query)["state"][0]
            fail = await client.post(
                "/oauth/authorize",
                headers={"Origin": "http://127.0.0.1:8000"},
                data={"state": st, "passphrase": "wrong-passphrase-value"},
            )
            assert fail.status_code == 401

        rate_limited = await client.post(
            "/oauth/authorize",
            headers={"Origin": "http://127.0.0.1:8000"},
            data={"state": "any", "passphrase": "wrong"},
        )
        assert rate_limited.status_code == 429
    server.login_failures.clear()


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("item_id", "item_category", "old_status", "new_status", "evidence_url", "confirm_completed", "confirm_update", "dry_run"),
    [
        ("interview-m2", "interview", "Not Started", "Completed", "", True, True, False),
        ("quiz-m2", "quiz", "Not Started", "Completed", "", True, False, True),
        ("lab-m2", "lab", "Not Started", "Completed", "https://github.com/yossefbelal1/Hivebox/pull/6", True, True, False),
        ("sec-2-1", "section", "In Progress", "Studied", "", False, True, False),
        ("sec-2-1", "section", "Studied", "Quiz Completed", "", False, True, False),
        ("sec-2-1", "section", "Quiz Completed", "Reviewed", "", False, True, False),
        ("sec-2-1", "section", "Reviewed", "Needs Review", "", False, True, False),
        ("sec-2-1", "section", "In Progress", "Blocked", "", False, True, False),
        ("sec-2-1", "section", "In Progress", "Not Started", "", False, True, False),
    ],
)
async def test_update_progress_canonical_statuses_optional_evidence_and_dispatch_inputs(
    monkeypatch,
    item_id,
    item_category,
    old_status,
    new_status,
    evidence_url,
    confirm_completed,
    confirm_update,
    dry_run,
):
    from types import SimpleNamespace

    monkeypatch.setattr(server, "get_access_token", lambda: SimpleNamespace(scopes=["roadmap:write"]))
    monkeypatch.setattr(server.settings, "github_token", "dummy-test-token")
    monkeypatch.setattr(server.socket, "getaddrinfo", lambda *a, **k: [(None, None, None, None, ("8.8.8.8", 443))])
    monkeypatch.setattr(server.asyncio, "sleep", lambda *_args: _no_wait())

    async def fake_progress(_client):
        return {"items": [{"id": item_id, "category": item_category, "status": old_status, "applicable": True}]}

    dispatched: list[dict] = []

    class FakeClient:
        async def __aenter__(self):
            return self

        async def __aexit__(self, *_args):
            return False

        async def post(self, _url, **kwargs):
            dispatched.append(kwargs.get("json", {}))
            return httpx.Response(204)

        async def get(self, _url, **_kwargs):
            run_ts = (datetime.now(timezone.utc) + timedelta(seconds=1)).strftime("%Y-%m-%dT%H:%M:%SZ")
            return httpx.Response(
                200,
                json={
                    "workflow_runs": [
                        {
                            "id": 12345,
                            "status": "completed",
                            "conclusion": "success",
                            "html_url": "https://github.com/yossefbelal1/sre-dev-roadmap/actions/runs/12345",
                            "created_at": run_ts,
                            "updated_at": run_ts,
                        }
                    ]
                },
            )

    monkeypatch.setattr(server, "_get_progress", fake_progress)
    monkeypatch.setattr(server, "_http_client", lambda: FakeClient())

    result = await server.update_progress(
        item_id=item_id,
        status=new_status,
        notes="Canonical MCP update validation test.",
        evidence_url=evidence_url,
        confirm_completed=confirm_completed,
        confirm_update=confirm_update,
        dry_run=dry_run,
    )
    assert result.state == "succeeded"
    assert len(dispatched) == 1
    assert dispatched[0]["ref"] == "main"
    assert dispatched[0]["inputs"] == {
        "item_id": item_id,
        "status": new_status,
        "notes": "Canonical MCP update validation test.",
        "evidence_url": evidence_url,
        "confirm_completed": confirm_completed,
        "dry_run": dry_run,
    }


@pytest.mark.asyncio
async def test_update_progress_policy_rejections_before_dispatch(monkeypatch):
    from types import SimpleNamespace

    monkeypatch.setattr(server, "get_access_token", lambda: SimpleNamespace(scopes=["roadmap:write"]))
    monkeypatch.setattr(server.settings, "github_token", "dummy-test-token")
    monkeypatch.setattr(server.socket, "getaddrinfo", lambda *a, **k: [(None, None, None, None, ("8.8.8.8", 443))])

    async def fake_progress(_client):
        return {
            "items": [
                {"id": "module-02", "category": "module", "status": "In Progress", "applicable": True},
                {"id": "sec-2-1", "category": "section", "status": "Blocked", "applicable": True},
                {"id": "interview-m2", "category": "interview", "status": "Not Started", "applicable": True},
                {"id": "ext-old", "category": "extension_section", "status": "Not Started", "applicable": False},
            ]
        }

    class FailIfCalledClient:
        async def __aenter__(self):
            return self

        async def __aexit__(self, *_args):
            return False

        async def post(self, *_args, **_kwargs):
            raise AssertionError("workflow dispatch should not be called on validation error")

    monkeypatch.setattr(server, "_get_progress", fake_progress)
    monkeypatch.setattr(server, "_http_client", lambda: FailIfCalledClient())

    # Module direct Completed rejected
    with pytest.raises(server.ProgressValidationError, match="module"):
        await server.update_progress(
            item_id="module-02",
            status="Completed",
            notes="Direct module completion must fail.",
            confirm_completed=True,
            confirm_update=True,
        )

    # Blocked -> Completed rejected
    with pytest.raises(server.ProgressValidationError, match="Blocked -> Completed"):
        await server.update_progress(
            item_id="sec-2-1",
            status="Completed",
            notes="Blocked item cannot jump to Completed.",
            confirm_completed=True,
            confirm_update=True,
        )

    # Missing confirm_completed on Completed rejected
    with pytest.raises(server.ProgressValidationError, match="confirm_completed"):
        await server.update_progress(
            item_id="interview-m2",
            status="Completed",
            notes="Missing explicit completion confirmation.",
            confirm_completed=False,
            confirm_update=True,
        )

    # Missing confirm_update on non-dry-run rejected
    with pytest.raises(server.ProgressValidationError, match="confirm_update"):
        await server.update_progress(
            item_id="interview-m2",
            status="Completed",
            notes="Missing confirm_update on real run.",
            confirm_completed=True,
            confirm_update=False,
            dry_run=False,
        )

    # Not Applicable item rejected
    with pytest.raises(server.ProgressValidationError, match="Not Applicable"):
        await server.update_progress(
            item_id="ext-old",
            status="In Progress",
            notes="Cannot update non-applicable item.",
            confirm_update=True,
        )

    # Provided evidence_url still enforces SSRF allowlist even when optional
    with pytest.raises(server.ProgressValidationError, match="approved public evidence domain"):
        await server.update_progress(
            item_id="interview-m2",
            status="Completed",
            notes="Disallowed evidence host.",
            evidence_url="https://untrusted.example.com/proof",
            confirm_completed=True,
            confirm_update=True,
        )


def test_safe_public_payload_rejects_item_missing_status():
    with pytest.raises(server.ProgressValidationError, match="invalid item"):
        server._safe_public_payload({"project": "sre-dev-roadmap", "items": [{"id": "module-01"}]})
