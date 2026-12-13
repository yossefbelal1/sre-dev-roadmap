"""Tests for hidden Dropbox OAuth2 authorization code exchange and env persistence."""

from __future__ import annotations

import base64
from pathlib import Path

import httpx
import pytest

from dropbox_sync.dropbox_client import DropboxAuthError
from dropbox_sync.oauth_exchange import (
    exchange_authorization_code,
    run_interactive_exchange,
    upsert_env_file,
)


def test_exchange_authorization_code_succeeds_and_never_leaks_secrets() -> None:
    def _handler(request: httpx.Request) -> httpx.Response:
        assert str(request.url) == "https://api.dropboxapi.com/oauth2/token"
        expected_basic = base64.b64encode(b"my-app-key:my-app-secret").decode("ascii")
        assert request.headers.get("Authorization") == f"Basic {expected_basic}"
        body = request.content.decode("utf-8")
        assert "grant_type=authorization_code" in body
        assert "code=fresh-one-time-code" in body
        return httpx.Response(
            200,
            json={
                "access_token": "short-lived-token-ignored",
                "refresh_token": "offline-refresh-token-xyz",
                "token_type": "bearer",
                "expires_in": 14400,
            },
        )

    with httpx.Client(transport=httpx.MockTransport(_handler)) as http_client:
        refresh = exchange_authorization_code(
            app_key="my-app-key",
            app_secret="my-app-secret",
            authorization_code="fresh-one-time-code",
            http_client=http_client,
        )
    assert refresh == "offline-refresh-token-xyz"


def test_exchange_rejects_missing_refresh_token_and_scrubs_failures() -> None:
    def _missing_refresh(_req: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"access_token": "only-short", "expires_in": 14400})

    with httpx.Client(transport=httpx.MockTransport(_missing_refresh)) as http_client:
        with pytest.raises(DropboxAuthError, match="token_access_type=offline"):
            exchange_authorization_code(
                app_key="k",
                app_secret="super-secret-value",
                authorization_code="secret-code-value",
                http_client=http_client,
            )

    def _bad_grant(_req: httpx.Request) -> httpx.Response:
        return httpx.Response(
            400,
            json={"error": "invalid_grant", "error_description": "expired code"},
        )

    with httpx.Client(transport=httpx.MockTransport(_bad_grant)) as http_client:
        with pytest.raises(DropboxAuthError) as exc_info:
            exchange_authorization_code(
                app_key="k-secret",
                app_secret="s-secret",
                authorization_code="c-secret",
                http_client=http_client,
            )
        msg = str(exc_info.value)
        assert "invalid_grant" in msg
        assert "s-secret" not in msg
        assert "c-secret" not in msg


def test_run_interactive_exchange_writes_env_atomically_preserving_secrets(
    tmp_path: Path,
) -> None:
    env_file = tmp_path / "dropbox-sync.env"
    env_file.write_text(
        "DROPBOX_REBASELINE_SECRET=" + ("a" * 64) + "\nGITHUB_TOKEN=existing-gh-pat\n",
        encoding="utf-8",
    )

    prompts = iter(
        [
            "new-app-key",
            "new-app-secret",
            "new-one-time-code",
            "",  # Keep existing GITHUB_TOKEN
        ]
    )

    def _handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "access_token": "short-access",
                "refresh_token": "new-refresh-token-val",
                "expires_in": 14400,
            },
        )

    with httpx.Client(transport=httpx.MockTransport(_handler)) as http_client:
        result = run_interactive_exchange(
            env_path=env_file,
            prompt_fn=lambda _label: next(prompts),
            http_client=http_client,
            owner_group=None,
        )

    assert result == {
        "status": "ok",
        "env_file": str(env_file),
        "refresh_token_saved": True,
        "rebaseline_secret_configured": True,
        "github_token_configured": True,
    }
    saved = env_file.read_text(encoding="utf-8")
    assert "DROPBOX_APP_KEY=new-app-key" in saved
    assert "DROPBOX_APP_SECRET=new-app-secret" in saved
    assert "DROPBOX_REFRESH_TOKEN=new-refresh-token-val" in saved
    assert "DROPBOX_ACCESS_TOKEN=\n" in saved
    assert "DROPBOX_REBASELINE_SECRET=" + ("a" * 64) in saved
    assert "GITHUB_TOKEN=existing-gh-pat" in saved
    assert "short-access" not in str(result)
    assert "new-app-secret" not in str(result)
    assert "new-refresh-token-val" not in str(result)

    # Also verify upsert_env_file generates rebaseline secret when absent
    env_file_2 = tmp_path / "fresh.env"
    res2 = upsert_env_file(
        env_file_2,
        app_key="k2",
        app_secret="s2",
        refresh_token="rt2",
        github_token="",
        owner_group=None,
    )
    assert res2 == {
        "refresh_token_saved": True,
        "rebaseline_secret_configured": True,
        "github_token_configured": False,
    }
