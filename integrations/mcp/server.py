"""Remote MCP gateway for the sanitized SRE Dev progress ledger.

All progress mutations are delegated to the repository's existing validated
GitHub Actions workflow. This service never writes progress.json itself.
"""

from __future__ import annotations

import asyncio
import html
import ipaddress
import json
import logging
import os
import re
import secrets
import socket
import time
from datetime import datetime, timezone
from typing import Any
from urllib.parse import urlencode, urlsplit

import httpx
from mcp.server.auth.middleware.auth_context import get_access_token
from mcp.server.auth.provider import (
    AccessToken,
    AuthorizationCode,
    AuthorizationParams,
    RefreshToken,
    construct_redirect_uri,
)
from mcp.server.auth.settings import AuthSettings, ClientRegistrationOptions
from mcp.server.fastmcp import FastMCP
from mcp.shared.auth import OAuthClientInformationFull, OAuthToken
from mcp.types import ToolAnnotations
from pydantic import AnyHttpUrl, BaseModel
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import HTMLResponse, RedirectResponse, Response
from starlette.routing import Route

LOG = logging.getLogger("sre_dev_mcp")
GITHUB_API = "https://api.github.com"
REPOSITORY = "yossefbelal1/sre-dev-roadmap"
PROGRESS_URL = "https://raw.githubusercontent.com/yossefbelal1/sre-dev-roadmap/main/static/data/progress.json"
WORKFLOW = "update-progress.yml"
EVIDENCE_HOSTS = {"github.com", "www.github.com", "raw.githubusercontent.com", "github.io", "devopsroadmap.io"}
ALLOWED_STATUSES = {
    "Not Started",
    "In Progress",
    "Studied",
    "Quiz Completed",
    "Reviewed",
    "Needs Review",
    "Completed",
    "Blocked",
}
PRIVATE_PATTERNS = re.compile(
    r"(?i)(github_pat_[A-Za-z0-9_]{20,}|gh[pousr]_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9_-]{20,}|"
    r"AKIA[0-9A-Z]{16}|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|"
    r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}|[A-Za-z]:\\(?:Users|Dev Courses)\\|"
    r"/Users/[A-Za-z0-9._-]+/|master[-_ ]profile|youssef[-_ ]kamel[-_ ]devops|"
    r"\b(?:salary|income|bank account|iban|passport|national id|medical|diagnosis|medication|family emergency|marital)\b)"
)
PUBLIC_ITEM_FIELDS = (
    "id",
    "category",
    "title",
    "track",
    "experience_scope",
    "applicable",
    "status",
    "study_stages",
    "subtopic_coverage",
    "assessment_metadata",
    "evidence_urls",
    "governance_note",
    "completion_date",
    "notes",
    "last_updated",
)


class OAuthState:
    """Minimal in-process OAuth AS. Production expects one worker/replica."""

    def __init__(self) -> None:
        self.clients: dict[str, OAuthClientInformationFull] = {}
        self.pending: dict[str, tuple[OAuthClientInformationFull, AuthorizationParams, float]] = {}
        self.codes: dict[str, AuthorizationCode] = {}
        self.access: dict[str, AccessToken] = {}
        self.refresh: dict[str, RefreshToken] = {}
        self.refresh_resources: dict[str, str | None] = {}
        self.access_refresh: dict[str, str] = {}
        self.refresh_access: dict[str, str] = {}

    async def get_client(self, client_id: str) -> OAuthClientInformationFull | None:
        return self.clients.get(client_id)

    async def register_client(self, client_info: OAuthClientInformationFull) -> None:
        if not client_info.client_id:
            raise ValueError("OAuth client ID is required")
        self.clients[client_info.client_id] = client_info

    async def authorize(self, client: OAuthClientInformationFull, params: AuthorizationParams) -> str:
        now = time.time()
        self.pending = {key: value for key, value in self.pending.items() if value[2] > now}
        self.codes = {key: value for key, value in self.codes.items() if value.expires_at > now}
        state = secrets.token_urlsafe(24)
        self.pending[state] = (client, params, time.time() + 300)
        query = urlencode({"state": state, "client": client.client_id or ""})
        return f"{settings.base_url}/oauth/authorize?{query}"

    async def load_authorization_code(self, client: OAuthClientInformationFull, authorization_code: str) -> AuthorizationCode | None:
        code = self.codes.get(authorization_code)
        if code and code.client_id == client.client_id and code.expires_at > time.time():
            return code
        return None

    async def exchange_authorization_code(self, client: OAuthClientInformationFull, authorization_code: AuthorizationCode) -> OAuthToken:
        self.codes.pop(authorization_code.code, None)
        token = secrets.token_urlsafe(40)
        scope = authorization_code.scopes or ["roadmap:read", "roadmap:write"]
        self.access[token] = AccessToken(
            token=token,
            client_id=authorization_code.client_id,
            scopes=scope,
            expires_at=int(time.time()) + 3600,
            resource=authorization_code.resource,
            subject="roadmap-user",
        )
        refresh_token = secrets.token_urlsafe(48)
        self.refresh[refresh_token] = RefreshToken(
            token=refresh_token,
            client_id=authorization_code.client_id,
            scopes=scope,
            expires_at=int(time.time() + 30 * 24 * 3600),
        )
        self.refresh_resources[refresh_token] = authorization_code.resource
        self.access_refresh[token] = refresh_token
        self.refresh_access[refresh_token] = token
        return OAuthToken(access_token=token, token_type="Bearer", expires_in=3600, refresh_token=refresh_token, scope=" ".join(scope))

    async def load_access_token(self, token: str) -> AccessToken | None:
        found = self.access.get(token)
        if found and (found.expires_at is None or found.expires_at > int(time.time())):
            return found
        return None

    async def load_refresh_token(self, client: OAuthClientInformationFull, refresh_token: str) -> RefreshToken | None:
        found = self.refresh.get(refresh_token)
        if found and found.client_id == client.client_id and found.expires_at > time.time():
            return found
        return None

    async def exchange_refresh_token(self, client: OAuthClientInformationFull, refresh_token: RefreshToken, scopes: list[str]) -> OAuthToken:
        self.refresh.pop(refresh_token.token, None)
        granted = scopes or refresh_token.scopes
        if not set(granted).issubset(set(refresh_token.scopes)):
            raise ValueError("Requested refresh scopes exceed the original grant")
        access = secrets.token_urlsafe(40)
        client_id = client.client_id or ""
        self.access[access] = AccessToken(token=access, client_id=client_id, scopes=granted, expires_at=int(time.time()) + 3600, subject="roadmap-user")
        replacement = secrets.token_urlsafe(48)
        self.refresh[replacement] = RefreshToken(token=replacement, client_id=client_id, scopes=granted, expires_at=int(time.time() + 30 * 24 * 3600))
        self.refresh_resources[replacement] = self.refresh_resources.pop(refresh_token.token, None)
        self.access[access].resource = self.refresh_resources[replacement]
        old_access = self.refresh_access.pop(refresh_token.token, None)
        if old_access:
            self.access_refresh.pop(old_access, None)
        self.access_refresh[access] = replacement
        self.refresh_access[replacement] = access
        return OAuthToken(access_token=access, token_type="Bearer", expires_in=3600, refresh_token=replacement, scope=" ".join(granted))

    async def revoke_token(self, token: AccessToken | RefreshToken) -> None:
        access = self.access.pop(token.token, None)
        refresh_key = token.token if isinstance(token, RefreshToken) else self.access_refresh.pop(token.token, None)
        if refresh_key:
            self.refresh.pop(refresh_key, None)
            self.refresh_resources.pop(refresh_key, None)
            linked_access = self.refresh_access.pop(refresh_key, None)
            if linked_access:
                self.access.pop(linked_access, None)
                self.access_refresh.pop(linked_access, None)
        if access:
            self.access_refresh.pop(access.token, None)


def _resolve_base_url() -> str:
    explicit = os.environ.get("MCP_PUBLIC_URL", "").strip()
    if explicit:
        return explicit.rstrip("/")
    render_url = os.environ.get("RENDER_EXTERNAL_URL", "").strip()
    if render_url:
        return render_url.rstrip("/")
    railway_domain = os.environ.get("RAILWAY_PUBLIC_DOMAIN", "").strip()
    if railway_domain:
        cleaned = railway_domain.removeprefix("https://").removeprefix("http://").rstrip("/")
        return f"https://{cleaned}"
    return "http://127.0.0.1:8000"


class Settings:
    def __init__(self) -> None:
        self.base_url = _resolve_base_url()
        self.login_passphrase = os.environ.get("MCP_LOGIN_PASSPHRASE", "")
        self.github_token = os.environ.get("GITHUB_TOKEN", "")
        self.allowed_origins = {
            "https://chatgpt.com",
            "https://chat.openai.com",
            self.base_url,
            *(origin.strip().rstrip("/") for origin in os.environ.get("MCP_ALLOWED_ORIGINS", "").split(",") if origin.strip()),
        }
        self.allowed_origins.add(self.base_url)
        self.log_level = os.environ.get("LOG_LEVEL", "INFO").upper()
        self.max_workers = int(os.environ.get("WEB_CONCURRENCY", "1"))


settings = Settings()
logging.basicConfig(level=settings.log_level, format="%(asctime)s %(levelname)s %(name)s %(message)s")
oauth = OAuthState()
login_failures: dict[str, list[float]] = {}


class ProgressValidationError(ValueError):
    pass


def _safe_public_payload(document: dict[str, Any]) -> dict[str, Any]:
    if document.get("project") != "sre-dev-roadmap" or not isinstance(document.get("items"), list):
        raise ProgressValidationError("Progress ledger schema is invalid")
    items = []
    for item in document["items"]:
        if not isinstance(item, dict) or not isinstance(item.get("id"), str) or not isinstance(item.get("status"), str):
            raise ProgressValidationError("Progress ledger contains an invalid item")
        safe_item = {key: item[key] for key in PUBLIC_ITEM_FIELDS if key in item}
        encoded = json.dumps(safe_item, ensure_ascii=False)
        if PRIVATE_PATTERNS.search(encoded):
            raise ProgressValidationError("Progress data failed the privacy guard")
        items.append(safe_item)
    summary_source = document.get("experience_summary", {})
    allowed_summary_fields = ("learning_stage", "practical_implementation", "operational_experience_years", "separation_note")
    summary = {key: summary_source[key] for key in allowed_summary_fields if key in summary_source} if isinstance(summary_source, dict) else {}
    if PRIVATE_PATTERNS.search(json.dumps(summary, ensure_ascii=False)):
        raise ProgressValidationError("Progress summary failed the privacy guard")
    return {
        "schema_version": document.get("schema_version"),
        "project": "sre-dev-roadmap",
        "last_updated": document.get("last_updated"),
        "experience_summary": summary,
        "items": items,
    }


async def _get_progress(client: httpx.AsyncClient) -> dict[str, Any]:
    response = await client.get(PROGRESS_URL, timeout=10)
    response.raise_for_status()
    return _safe_public_payload(response.json())


def _http_client() -> httpx.AsyncClient:
    return httpx.AsyncClient(timeout=httpx.Timeout(10.0, connect=4.0))


def _validate_notes(notes: str) -> str:
    clean = " ".join(notes.strip().split())
    if not clean or len(clean) > 1200:
        raise ProgressValidationError("notes must be 1–1200 characters")
    if PRIVATE_PATTERNS.search(clean):
        raise ProgressValidationError("notes contain content disallowed by the public privacy policy")
    return clean


def _validate_evidence_url(value: str) -> str:
    clean = value.strip()
    if not clean:
        return ""
    if any(ch.isspace() for ch in clean):
        raise ProgressValidationError("evidence_url must not contain whitespace")
    parsed = urlsplit(clean)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        raise ProgressValidationError("evidence_url must be a public HTTPS URL")
    host = parsed.hostname.lower().rstrip(".")
    if host in {"localhost", "localhost.localdomain"}:
        raise ProgressValidationError("Private or localhost evidence URLs are not allowed")
    if host not in EVIDENCE_HOSTS and not host.endswith(".github.io"):
        raise ProgressValidationError("Evidence host is not in the approved public evidence domain list")
    if parsed.port not in (None, 443):
        raise ProgressValidationError("Evidence URLs may use only the default HTTPS port")
    try:
        literal = ipaddress.ip_address(host)
        if not literal.is_global:
            raise ProgressValidationError("Evidence URL cannot use private, loopback, link-local, reserved, or non-global IPs")
    except ValueError:
        pass
    try:
        addresses = socket.getaddrinfo(parsed.hostname, 443, type=socket.SOCK_STREAM)
        if not addresses or any(not ipaddress.ip_address(record[4][0]).is_global for record in addresses):
            raise ProgressValidationError("evidence_url must resolve only to public IP addresses")
    except socket.gaierror as exc:
        raise ProgressValidationError("evidence_url host could not be resolved") from exc
    return clean


def _require_scope(scope: str) -> None:
    token = get_access_token()
    if token is None or scope not in token.scopes:
        raise PermissionError(f"Missing required OAuth scope: {scope}")


def _check_transition(
    old: str,
    new: str,
    *,
    category: str | None = None,
    applicable: bool = True,
) -> None:
    if new not in ALLOWED_STATUSES:
        raise ProgressValidationError("status is not an allowed progress status")
    if not applicable:
        raise ProgressValidationError("Cannot update Not Applicable item")
    if category == "module" and new == "Completed":
        raise ProgressValidationError(
            "Cannot mark module Completed directly; complete its applicable learning workflow items instead"
        )
    if old == "Blocked" and new == "Completed":
        raise ProgressValidationError(
            "Invalid transition Blocked -> Completed; resolve blocker via In Progress or Needs Review first"
        )


def _validate_item_id(item_id: str, valid_ids: set[str]) -> str:
    clean_id = item_id.strip()
    if len(clean_id) > 100 or not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,99}", clean_id):
        raise ProgressValidationError("item_id has an invalid format")
    if clean_id not in valid_ids:
        raise ProgressValidationError("Unknown item_id; use get_current_progress for valid IDs")
    return clean_id


def _github_headers() -> dict[str, str]:
    if not settings.github_token:
        raise RuntimeError("Server is not configured with GitHub Actions credentials")
    return {"Authorization": f"Bearer {settings.github_token}", "Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}


class GetProgressResult(BaseModel):
    progress: dict[str, Any]


class UpdateResult(BaseModel):
    state: str
    dry_run: bool
    message: str
    workflow_run: dict[str, Any] | None = None


class WorkflowRunsResult(BaseModel):
    workflow_runs: list[dict[str, Any]]


auth_settings = AuthSettings(
    issuer_url=AnyHttpUrl(settings.base_url),
    resource_server_url=AnyHttpUrl(f"{settings.base_url}/mcp"),
    required_scopes=[],
    client_registration_options=ClientRegistrationOptions(
        enabled=True,
        valid_scopes=["roadmap:read", "roadmap:write"],
        default_scopes=["roadmap:read", "roadmap:write"],
    ),
    validate_token_resource=True,
)

mcp = FastMCP("SRE Dev Roadmap", auth=auth_settings, auth_server_provider=oauth, host="0.0.0.0", port=8000, streamable_http_path="/mcp", stateless_http=True)


@mcp.tool(description="Read the latest sanitized public SRE Dev progress ledger as decoded structured JSON. Requires roadmap:read. Private Dropbox records are never included.", annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=False))
async def get_current_progress() -> GetProgressResult:
    _require_scope("roadmap:read")
    async with _http_client() as client:
        return GetProgressResult(progress=await _get_progress(client))


@mcp.tool(description="Requires roadmap:write. Validate and dispatch a progress update to the existing GitHub Actions workflow. Real updates require confirm_update=true; Completed also requires confirm_completed=true (modules cannot be marked Completed directly). Optional evidence_url values must be allowlisted public HTTPS URLs and are validated without fetching them. Use dry_run=true for validation without changing the ledger.", annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=True, idempotentHint=False, openWorldHint=False))
async def update_progress(
    item_id: str,
    status: str,
    notes: str,
    evidence_url: str = "",
    confirm_completed: bool = False,
    confirm_update: bool = False,
    dry_run: bool = False,
) -> UpdateResult:
    _require_scope("roadmap:write")
    if status not in ALLOWED_STATUSES:
        raise ProgressValidationError("status is not an allowed progress status")
    clean_notes = _validate_notes(notes)
    clean_evidence = _validate_evidence_url(evidence_url)
    async with _http_client() as client:
        ledger = await _get_progress(client)
        items = {entry["id"]: entry for entry in ledger["items"]}
        clean_id = _validate_item_id(item_id, set(items))
        target = items[clean_id]
        _check_transition(
            target["status"],
            status,
            category=target.get("category"),
            applicable=target.get("applicable", True),
        )
        if status == "Completed" and not confirm_completed:
            raise ProgressValidationError("Completed requires explicit confirm_completed=true")
        if not dry_run and not confirm_update:
            raise ProgressValidationError("Real updates require explicit confirm_update=true")
        body = {
            "ref": "main",
            "inputs": {
                "item_id": clean_id,
                "status": status,
                "notes": clean_notes,
                "evidence_url": clean_evidence,
                "confirm_completed": confirm_completed,
                "dry_run": dry_run,
            },
        }
        started = datetime.now(timezone.utc)
        dispatch_url = f"{GITHUB_API}/repos/{REPOSITORY}/actions/workflows/{WORKFLOW}/dispatches"
        dispatched = await client.post(dispatch_url, headers=_github_headers(), json=body, timeout=15)
        if dispatched.status_code != 204:
            LOG.warning("workflow_dispatch rejected status=%s", dispatched.status_code)
            raise RuntimeError(f"GitHub rejected workflow dispatch with HTTP {dispatched.status_code}")
        try:
            runs = await _find_run(client, started)
        except TimeoutError:
            return UpdateResult(state="dispatch_accepted", dry_run=dry_run, message="Dispatch was accepted, but GitHub status lookup timed out. Check get_workflow_status before treating the update as complete.")
        if not runs:
            return UpdateResult(state="dispatch_accepted", dry_run=dry_run, message="GitHub accepted dispatch; workflow run is not visible yet. Verify with get_workflow_status.")
        try:
            for attempt in range(8):
                if runs.get("status") == "completed":
                    break
                await asyncio.sleep(min(1 + attempt, 3))
                runs = await _get_run(client, int(runs["id"])) or runs
        except TimeoutError:
            return UpdateResult(state="in_progress", dry_run=dry_run, workflow_run=runs, message="Workflow run was found, but status polling timed out. Check get_workflow_status before treating the update as complete.")
        if runs.get("status") != "completed":
            state = "in_progress"
        else:
            state = "succeeded" if runs.get("conclusion") == "success" else "failed"
        return UpdateResult(
            state=state,
            dry_run=dry_run,
            message=f"Workflow outcome: {state}." if state in {"succeeded", "failed"} else "Workflow is still running; use get_workflow_status to verify its final outcome.",
            workflow_run=runs,
        )


async def _find_run(client: httpx.AsyncClient, after: datetime) -> dict[str, Any] | None:
    endpoint = f"{GITHUB_API}/repos/{REPOSITORY}/actions/workflows/{WORKFLOW}/runs"
    for attempt in range(5):
        response = await _retry_get(client, endpoint, params={"branch": "main", "event": "workflow_dispatch", "per_page": 5})
        if response.status_code == 200:
            for run in response.json().get("workflow_runs", []):
                if run.get("created_at") and datetime.fromisoformat(run["created_at"].replace("Z", "+00:00")) >= after:
                    return {key: run.get(key) for key in ("id", "status", "conclusion", "html_url", "created_at", "updated_at")}
        await asyncio.sleep(min(1 + attempt, 4))
    return None


async def _retry_get(client: httpx.AsyncClient, url: str, params: dict[str, Any] | None = None) -> httpx.Response:
    error = None
    for attempt in range(3):
        try:
            response = await client.get(url, headers=_github_headers(), params=params, timeout=8)
            if response.status_code < 500 and response.status_code != 429:
                return response
            error = RuntimeError(f"GitHub returned HTTP {response.status_code}")
        except httpx.HTTPError as exc:
            error = exc
        if attempt < 2:
            await asyncio.sleep(0.25 * (2 ** attempt))
    raise TimeoutError("GitHub API retry limit reached") from error


async def _get_run(client: httpx.AsyncClient, run_id: int) -> dict[str, Any] | None:
    url = f"{GITHUB_API}/repos/{REPOSITORY}/actions/runs/{run_id}"
    response = await _retry_get(client, url)
    if response.status_code != 200:
        return None
    run = response.json()
    return {key: run.get(key) for key in ("id", "status", "conclusion", "html_url", "created_at", "updated_at")}


@mcp.tool(description="Requires roadmap:read. Get recent runs of the validated progress update workflow, including exact run IDs, status, conclusion and URL.", annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=False))
async def get_workflow_status(limit: int = 5) -> WorkflowRunsResult:
    _require_scope("roadmap:read")
    count = max(1, min(int(limit), 20))
    endpoint = f"{GITHUB_API}/repos/{REPOSITORY}/actions/workflows/{WORKFLOW}/runs"
    async with _http_client() as client:
        response = await _retry_get(client, endpoint, params={"branch": "main", "event": "workflow_dispatch", "per_page": count})
        if response.status_code != 200:
            LOG.warning("workflow runs lookup failed status=%s", response.status_code)
            raise RuntimeError(f"GitHub workflow status lookup failed with HTTP {response.status_code}")
        return WorkflowRunsResult(workflow_runs=[
            {key: row.get(key) for key in ("id", "status", "conclusion", "html_url", "created_at", "updated_at")}
            for row in response.json().get("workflow_runs", [])[:count]
        ])


async def health(_: Request) -> Response:
    return Response(content='{"status":"ok","service":"sre-dev-roadmap-mcp"}', media_type="application/json")


async def authorize_page(request: Request) -> Response:
    if not settings.login_passphrase:
        return Response("OAuth login is not configured", status_code=503)
    state = request.query_params.get("state", "")
    pending = oauth.pending.get(state)
    if not pending or pending[2] < time.time():
        return Response("Authorization request expired or invalid", status_code=400)
    response = HTMLResponse(
        '<!doctype html><meta charset="utf-8"><title>SRE Roadmap authorization</title>'
        '<h1>Connect SRE Dev Roadmap</h1><p>Enter your private access passphrase to authorize this ChatGPT connection.</p>'
        '<form method="post" action="/oauth/authorize">'
        f'<input type="hidden" name="state" value="{html.escape(state, quote=True)}">'
        '<label>Passphrase <input type="password" name="passphrase" autocomplete="current-password" required></label>'
        '<button type="submit">Authorize</button></form>'
    )
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Content-Security-Policy"] = "default-src 'none'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'"
    return response


async def authorize_submit(request: Request) -> Response:
    origin = request.headers.get("origin")
    if origin and origin.rstrip("/") != settings.base_url:
        return Response("Authorization request origin is not allowed", status_code=403)
    form = await request.form()
    state = str(form.get("state", ""))
    supplied = str(form.get("passphrase", ""))
    remote = request.client.host if request.client else "unknown"
    now = time.time()
    recent = [stamp for stamp in login_failures.get(remote, []) if stamp > now - 900]
    login_failures[remote] = recent
    if len(recent) >= 8:
        return Response("Too many authorization attempts. Try again later.", status_code=429)
    pending = oauth.pending.pop(state, None)
    if not pending or pending[2] < time.time():
        return Response("Authorization request expired or invalid", status_code=400)
    expected = settings.login_passphrase
    if not expected or not secrets.compare_digest(supplied, expected):
        recent.append(now)
        login_failures[remote] = recent
        return Response("Authorization denied", status_code=401)
    login_failures.pop(remote, None)
    client, params, _expiry = pending
    assert client.client_id is not None
    code = AuthorizationCode(
        code=secrets.token_urlsafe(32),
        client_id=client.client_id,
        scopes=params.scopes or ["roadmap:read", "roadmap:write"],
        expires_at=time.time() + 300,
        code_challenge=params.code_challenge,
        redirect_uri=params.redirect_uri,
        redirect_uri_provided_explicitly=params.redirect_uri_provided_explicitly,
        resource=params.resource,
    )
    oauth.codes[code.code] = code
    return RedirectResponse(construct_redirect_uri(str(params.redirect_uri), code=code.code, state=params.state), status_code=302)


async def origin_guard(request: Request, call_next):
    origin = request.headers.get("origin")
    if origin and origin.rstrip("/") not in settings.allowed_origins:
        return Response("Origin not allowed", status_code=403)
    return await call_next(request)


def build_app():
    if not settings.base_url.startswith("https://") and not settings.base_url.startswith("http://127.0.0.1"):
        raise RuntimeError("MCP_PUBLIC_URL must use HTTPS outside local development")
    if len(settings.login_passphrase) < 24:
        raise RuntimeError("MCP_LOGIN_PASSPHRASE must contain at least 24 characters")
    if settings.max_workers != 1:
        raise RuntimeError("OAuth state is in-memory; WEB_CONCURRENCY must be exactly 1")
    if not settings.github_token:
        LOG.warning("GITHUB_TOKEN is unset; read-only public progress remains available, workflow tools will return a configuration error")
    routes = [
        Route("/healthz", health, methods=["GET"]),
        Route("/oauth/authorize", authorize_page, methods=["GET"]),
        Route("/oauth/authorize", authorize_submit, methods=["POST"]),
    ]
    app = mcp.streamable_http_app()
    app.routes.extend(routes)
    app.add_middleware(BaseHTTPMiddleware, dispatch=origin_guard)
    return app


app = build_app()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", "8000")), timeout_keep_alive=30, access_log=False)
