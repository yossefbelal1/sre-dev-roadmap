"""Tests for Dropbox OAuth2 refresh-token renewal, expiry handling, and restart survival."""

from __future__ import annotations

import asyncio
import base64
import json
from pathlib import Path
from typing import Any

import httpx
import pytest

from conftest import sign_dropbox_body
from dropbox_sync.app import create_app
from dropbox_sync.config import SyncSettings
from dropbox_sync.db import SyncStore
from dropbox_sync.dropbox_client import (
    DropboxAuthError,
    DropboxTransientError,
    HttpxDropboxClient,
)
from dropbox_sync.integrity import initialize_baseline
from dropbox_sync.logging_utils import REDACTED, scrub_text


class _FakeClock:
    def __init__(self, initial: float = 1000.0) -> None:
        self.now = initial

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds


async def test_oauth_refresh_exchanges_empty_token_proactively_renews_and_retries_on_401() -> None:
    clock = _FakeClock(1000.0)
    token_calls = 0
    list_calls = 0
    download_calls = 0
    seen_auth_headers: list[str] = []
    force_401_once = False

    def _handler(request: httpx.Request) -> httpx.Response:
        nonlocal token_calls, list_calls, download_calls, force_401_once
        if str(request.url) == "https://api.dropboxapi.com/oauth2/token":
            token_calls += 1
            expected_basic = base64.b64encode(b"dbx-app-key:dbx-app-secret").decode("ascii")
            assert request.headers.get("Authorization") == f"Basic {expected_basic}"
            body = request.content.decode("utf-8")
            assert "grant_type=refresh_token" in body
            assert "refresh_token=dbx-refresh-secret-token" in body
            return httpx.Response(
                200,
                json={
                    "access_token": f"access-token-v{token_calls}",
                    "token_type": "bearer",
                    "expires_in": 300,
                },
            )

        auth_header = request.headers.get("Authorization", "")
        seen_auth_headers.append(auth_header)
        if force_401_once:
            force_401_once = False
            return httpx.Response(401, json={"error_summary": "expired_access_token/."})

        if str(request.url) == "https://api.dropboxapi.com/2/files/list_folder":
            list_calls += 1
            return httpx.Response(
                200,
                json={"entries": [], "cursor": f"c-{list_calls}", "has_more": False},
            )

        if str(request.url) == "https://content.dropboxapi.com/2/files/download":
            download_calls += 1
            return httpx.Response(200, content=b"---\nitem_id: x\n---\n")

        return httpx.Response(404)

    transport = httpx.MockTransport(_handler)
    async with httpx.AsyncClient(transport=transport) as http_client:
        client = HttpxDropboxClient(
            "",
            app_key="dbx-app-key",
            app_secret="dbx-app-secret",
            refresh_token="dbx-refresh-secret-token",
            http_client=http_client,
            clock=clock,
            expiry_leeway_seconds=60.0,
        )

        # 1. Startup without static DROPBOX_ACCESS_TOKEN exchanges refresh token automatically.
        r1 = await client.list_folder("/Documents/Progress Updates")
        assert r1.cursor == "c-1"
        assert token_calls == 1
        assert seen_auth_headers[-1] == "Bearer access-token-v1"

        # 2. Within valid window (clock + 100s < 240s threshold): reuses cached token.
        clock.advance(100.0)
        await client.download_file("/Documents/Progress Updates/a.md")
        assert token_calls == 1
        assert download_calls == 1
        assert seen_auth_headers[-1] == "Bearer access-token-v1"

        # 3. Entering leeway window (clock + 150s => 250s >= 300 - 60): proactively renews.
        clock.advance(150.0)
        r2 = await client.list_folder("/Documents/Progress Updates")
        assert r2.cursor == "c-2"
        assert token_calls == 2
        assert seen_auth_headers[-1] == "Bearer access-token-v2"

        # 4. Unexpected server-side 401 expiry triggers refresh and seamless retry once.
        force_401_once = True
        raw = await client.download_file("/Documents/Progress Updates/a.md")
        assert b"item_id: x" in raw
        assert token_calls == 3
        assert seen_auth_headers[-2:] == ["Bearer access-token-v2", "Bearer access-token-v3"]


async def test_oauth_refresh_lock_prevents_concurrent_duplicate_refresh() -> None:
    token_calls = 0

    async def _async_handler(request: httpx.Request) -> httpx.Response:
        nonlocal token_calls
        if str(request.url) == "https://api.dropboxapi.com/oauth2/token":
            token_calls += 1
            await asyncio.sleep(0.02)
            return httpx.Response(
                200,
                json={"access_token": "single-shared-token", "expires_in": 3600},
            )
        return httpx.Response(200, json={"entries": [], "cursor": "c-ok", "has_more": False})

    async with httpx.AsyncClient(transport=httpx.MockTransport(_async_handler)) as http_client:
        client = HttpxDropboxClient(
            "",
            app_key="k",
            app_secret="s",
            refresh_token="rt",
            http_client=http_client,
        )
        res_a, res_b = await asyncio.gather(
            client.list_folder("/Documents/Progress Updates"),
            client.list_folder("/Documents/Progress Updates"),
        )
        assert res_a.cursor == "c-ok"
        assert res_b.cursor == "c-ok"
        assert token_calls == 1


async def test_oauth_refresh_auth_and_transient_errors_scrubbed() -> None:
    modes = ["revoked", "rate_limit"]

    def _handler(request: httpx.Request) -> httpx.Response:
        mode = modes[0]
        if mode == "revoked":
            return httpx.Response(
                400,
                json={"error": "invalid_grant", "error_description": "refresh token revoked"},
            )
        return httpx.Response(503, headers={"Retry-After": "12"})

    async with httpx.AsyncClient(transport=httpx.MockTransport(_handler)) as http_client:
        client = HttpxDropboxClient(
            "stale-initial",
            app_key="k",
            app_secret="s-secret",
            refresh_token="refresh-secret-999",
            http_client=http_client,
            clock=_FakeClock(500.0),
        )
        # Force expiry window
        client._token_expires_at = 510.0  # noqa: SLF001

        with pytest.raises(DropboxAuthError, match="invalid_grant"):
            await client.list_folder("/Documents/Progress Updates")
        assert client._access_token == ""  # noqa: SLF001

        modes[0] = "rate_limit"
        with pytest.raises(DropboxTransientError) as exc_info:
            await client.list_folder("/Documents/Progress Updates")
        assert exc_info.value.retry_after == 12.0


def test_sync_settings_oauth_validation_and_secret_scrubbing() -> None:
    with pytest.raises(ValueError, match="DROPBOX_APP_KEY"):
        SyncSettings(dropbox_app_secret="sec", dropbox_refresh_token="ref")

    with pytest.raises(ValueError, match="Either DROPBOX_ACCESS_TOKEN"):
        SyncSettings.from_env({"DROPBOX_APP_SECRET": "sec"}, require_secrets=True)

    valid = SyncSettings.from_env(
        {
            "DROPBOX_APP_KEY": "app-k",
            "DROPBOX_APP_SECRET": "app-sec-xyz",
            "DROPBOX_REFRESH_TOKEN": "ref-tok-xyz",
        },
        require_secrets=True,
    )
    assert valid.dropbox_oauth_refresh_enabled is True
    assert "ref-tok-xyz" in valid.configured_secrets()
    assert scrub_text("failed ref-tok-xyz and app-sec-xyz", valid.configured_secrets()) == (
        f"failed {REDACTED} and {REDACTED}"
    )


async def test_service_continues_syncing_after_restart_using_refresh_token(
    tmp_path: Path,
) -> None:
    db_file = tmp_path / "oauth_restart.sqlite3"
    token_epoch = 0
    dropbox_files: dict[str, bytes] = {
        "/documents/progress updates/2026-12-12-m2.md": (
            b"---\n"
            b"item_id: module-02\n"
            b"status: In Progress\n"
            b"updated_at: 2026-12-12\n"
            b"summary: Verified Linux troubleshooting drills after restart.\n"
            b"---\n"
        )
    }

    def _handler(request: httpx.Request) -> httpx.Response:
        nonlocal token_epoch
        url = str(request.url)
        if url == "https://api.dropboxapi.com/oauth2/token":
            token_epoch += 1
            return httpx.Response(
                200,
                json={"access_token": f"fresh-epoch-{token_epoch}", "expires_in": 14400},
            )
        auth_hdr = request.headers.get("Authorization", "")
        if not auth_hdr.startswith("Bearer fresh-epoch-"):
            return httpx.Response(401, json={"error_summary": "expired_access_token"})
        if url == "https://api.dropboxapi.com/2/files/list_folder":
            return httpx.Response(200, json={"entries": [], "cursor": "c-base", "has_more": False})
        if url == "https://api.dropboxapi.com/2/files/list_folder/continue":
            return httpx.Response(
                200,
                json={
                    "entries": [
                        {
                            ".tag": "file",
                            "name": "2026-12-12-m2.md",
                            "path_lower": "/documents/progress updates/2026-12-12-m2.md",
                            "path_display": "/Documents/Progress Updates/2026-12-12-m2.md",
                            "id": "id:m2",
                            "rev": "rev-m2",
                            "content_hash": "hash-m2",
                            "size": 120,
                        }
                    ],
                    "cursor": "c-next",
                    "has_more": False,
                },
            )
        if url == "https://content.dropboxapi.com/2/files/download":
            api_arg: dict[str, Any] = json.loads(request.headers["Dropbox-API-Arg"])
            return httpx.Response(200, content=dropbox_files[api_arg["path"].lower()])
        return httpx.Response(404)

    settings = SyncSettings(
        dropbox_app_key="app-k",
        dropbox_app_secret="app-sec-restart-test",
        dropbox_refresh_token="refresh-tok-restart-test",
        dropbox_access_token="",
        dropbox_db_path=str(db_file),
    )

    # Boot 1: initialize baseline with empty DROPBOX_ACCESS_TOKEN (exchanges refresh_token).
    async with httpx.AsyncClient(transport=httpx.MockTransport(_handler)) as http1:
        client1 = HttpxDropboxClient(
            settings.dropbox_access_token,
            app_key=settings.dropbox_app_key,
            app_secret=settings.dropbox_app_secret,
            refresh_token=settings.dropbox_refresh_token,
            http_client=http1,
        )
        store1 = SyncStore(db_file, folder_prefix=settings.dropbox_folder_prefix)
        init_res = await initialize_baseline(
            client1, store1, folder_prefix=settings.dropbox_folder_prefix
        )
        assert init_res.initialized is True
        assert token_epoch == 1
        store1.close()

    # Boot 2: fresh app after restart with empty access token -> re-exchanges refresh_token.
    async with httpx.AsyncClient(transport=httpx.MockTransport(_handler)) as http2:
        client2 = HttpxDropboxClient(
            settings.dropbox_access_token,
            app_key=settings.dropbox_app_key,
            app_secret=settings.dropbox_app_secret,
            refresh_token=settings.dropbox_refresh_token,
            http_client=http2,
        )
        app2 = create_app(settings, client=client2, start_worker=False)
        try:
            body = json.dumps({"list_folder": {"accounts": ["dbid:acct-1"]}}).encode("utf-8")
            sig = sign_dropbox_body(body, settings.dropbox_app_secret)
            async with httpx.AsyncClient(
                transport=httpx.ASGITransport(app=app2),
                base_url="http://testserver",
            ) as api_client:
                resp = await api_client.post(
                    "/webhooks/dropbox",
                    content=body,
                    headers={"X-Dropbox-Signature": sig, "X-Dropbox-Delivery": "restart-d1"},
                )
                assert resp.status_code == 200
            assert await app2.state.worker.run_once() is True
            assert token_epoch == 2
            outbox = app2.state.store.list_outbox_items()
            assert len(outbox) == 1
            assert outbox[0].item_id == "module-02"
        finally:
            app2.state.store.close()
