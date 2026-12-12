"""Secure interactive Dropbox OAuth2 Authorization Code exchange utility.

Reads credentials directly via hidden terminal prompts (getpass), exchanges a
fresh one-time authorization code for a refresh token, writes /etc/dropbox-sync/
dropbox-sync.env atomically (0640 root:dropboxsync), and never logs or prints
any secret, code, or token.
"""

from __future__ import annotations

import argparse
import getpass
import json
import os
import secrets
import shutil
import sys
import tempfile
from collections.abc import Callable
from pathlib import Path

import httpx

from dropbox_sync.dropbox_client import DROPBOX_API_BASE, DropboxAuthError, DropboxError
from dropbox_sync.logging_utils import scrub_text

DEFAULT_ENV_PATH = Path("/etc/dropbox-sync/dropbox-sync.env")


def exchange_authorization_code(
    *,
    app_key: str,
    app_secret: str,
    authorization_code: str,
    http_client: httpx.Client | None = None,
    timeout_seconds: float = 30.0,
) -> str:
    """Exchange a one-time Dropbox authorization code for an offline refresh token."""
    clean_key = app_key.strip()
    clean_secret = app_secret.strip()
    clean_code = authorization_code.strip()

    if not clean_key or not clean_secret or not clean_code:
        raise ValueError("app_key, app_secret, and authorization_code must all be non-empty.")

    owns_client = http_client is None
    client = http_client or httpx.Client(timeout=timeout_seconds)
    try:
        try:
            response = client.post(
                f"{DROPBOX_API_BASE}/oauth2/token",
                auth=(clean_key, clean_secret),
                data={
                    "grant_type": "authorization_code",
                    "code": clean_code,
                },
            )
        except (httpx.TimeoutException, httpx.TransportError) as exc:
            raise DropboxError("Network error calling Dropbox /oauth2/token.") from exc

        if not (200 <= response.status_code < 300):
            err_code = ""
            try:
                err_json = response.json()
                if isinstance(err_json, dict) and err_json.get("error"):
                    err_code = str(err_json["error"])
            except ValueError:
                pass
            safe_detail = scrub_text(
                err_code or f"http_{response.status_code}",
                (clean_key, clean_secret, clean_code),
            )
            raise DropboxAuthError(
                f"Dropbox authorization code exchange failed "
                f"(status={response.status_code}, detail={safe_detail})."
            )

        try:
            payload = response.json()
        except ValueError as exc:
            raise DropboxError("Dropbox /oauth2/token returned invalid JSON.") from exc

        if not isinstance(payload, dict):
            raise DropboxError("Dropbox /oauth2/token returned unexpected payload.")

        refresh_token = str(payload.get("refresh_token", "")).strip()
        if not refresh_token:
            raise DropboxAuthError(
                "Dropbox response did not include refresh_token. "
                "Re-authorize with token_access_type=offline."
            )
        return refresh_token
    finally:
        if owns_client:
            client.close()


def _parse_existing_env(env_path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if not env_path.exists():
        return values
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        values[key.strip()] = val.strip()
    return values


def upsert_env_file(
    env_path: Path,
    *,
    app_key: str,
    app_secret: str,
    refresh_token: str,
    github_token: str = "",
    owner_group: str | None = "dropboxsync",
) -> dict[str, bool]:
    """Atomically write updated Dropbox OAuth credentials into the service env file."""
    existing = _parse_existing_env(env_path)
    rebaseline_secret = existing.get("DROPBOX_REBASELINE_SECRET", "").strip()
    if len(rebaseline_secret) < 32:
        rebaseline_secret = secrets.token_hex(32)

    resolved_github_token = github_token.strip() or existing.get("GITHUB_TOKEN", "").strip()

    folder_prefix = existing.get("DROPBOX_FOLDER_PREFIX", "Documents/Progress Updates/")
    db_path = existing.get("DROPBOX_DB_PATH", "/var/lib/dropbox-sync/dropbox_sync.sqlite3")
    lines = [
        "# Managed root-only configuration for dropbox-sync (port 8090)",
        "# Permissions: root:dropboxsync 0640",
        f"DROPBOX_APP_KEY={app_key.strip()}",
        f"DROPBOX_APP_SECRET={app_secret.strip()}",
        f"DROPBOX_REFRESH_TOKEN={refresh_token.strip()}",
        "DROPBOX_ACCESS_TOKEN=",
        f"DROPBOX_FOLDER_PREFIX={folder_prefix}",
        f"DROPBOX_DB_PATH={db_path}",
        f"DROPBOX_WEBHOOK_MAX_BYTES={existing.get('DROPBOX_WEBHOOK_MAX_BYTES', '65536')}",
        f"DROPBOX_WORKER_POLL_SECONDS={existing.get('DROPBOX_WORKER_POLL_SECONDS', '5.0')}",
        f"DROPBOX_REBASELINE_SECRET={rebaseline_secret}",
        f"MAX_MARKDOWN_BYTES={existing.get('MAX_MARKDOWN_BYTES', '65536')}",
        f"LOG_LEVEL={existing.get('LOG_LEVEL', 'INFO')}",
        f"GITHUB_TOKEN={resolved_github_token}",
        f"GITHUB_REPOSITORY={existing.get('GITHUB_REPOSITORY', 'yossefbelal1/sre-dev-roadmap')}",
        f"GITHUB_WORKFLOW_ID={existing.get('GITHUB_WORKFLOW_ID', 'update-progress.yml')}",
        f"GITHUB_WORKFLOW_REF={existing.get('GITHUB_WORKFLOW_REF', 'main')}",
    ]

    env_path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=".dropbox-sync.env.", dir=str(env_path.parent))
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write("\n".join(lines) + "\n")
        os.chmod(tmp_path, 0o640)
        if owner_group:
            try:
                shutil.chown(tmp_path, user="root", group=owner_group)
            except LookupError:
                pass
        os.replace(tmp_path, env_path)
    except Exception:
        tmp_path.unlink(missing_ok=True)
        raise

    return {
        "refresh_token_saved": True,
        "rebaseline_secret_configured": len(rebaseline_secret) >= 32,
        "github_token_configured": bool(resolved_github_token),
    }


def run_interactive_exchange(
    *,
    env_path: Path = DEFAULT_ENV_PATH,
    prompt_fn: Callable[[str], str] = getpass.getpass,
    http_client: httpx.Client | None = None,
    owner_group: str | None = "dropboxsync",
) -> dict[str, object]:
    """Prompt silently for App Key/Secret/Code, exchange for refresh token, and save env."""
    existing = _parse_existing_env(env_path)
    app_key = prompt_fn("Enter DROPBOX_APP_KEY (input hidden): ").strip()
    app_secret = prompt_fn("Enter DROPBOX_APP_SECRET (input hidden): ").strip()
    auth_code = prompt_fn("Enter NEW Dropbox Authorization Code (input hidden): ").strip()

    has_existing_gh = bool(existing.get("GITHUB_TOKEN", "").strip())
    gh_prompt = (
        "Enter GITHUB_TOKEN (input hidden, Enter to keep existing): "
        if has_existing_gh
        else "Enter GITHUB_TOKEN for yossefbelal1/sre-dev-roadmap (input hidden, optional now): "
    )
    github_token = prompt_fn(gh_prompt).strip()

    refresh_token = exchange_authorization_code(
        app_key=app_key,
        app_secret=app_secret,
        authorization_code=auth_code,
        http_client=http_client,
    )
    save_status = upsert_env_file(
        env_path,
        app_key=app_key,
        app_secret=app_secret,
        refresh_token=refresh_token,
        github_token=github_token,
        owner_group=owner_group,
    )
    return {
        "status": "ok",
        "env_file": str(env_path),
        **save_status,
    }


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for hidden Dropbox authorization code exchange."""
    parser = argparse.ArgumentParser(
        prog="dropbox-sync-oauth-exchange",
        description="Exchange a fresh Dropbox OAuth code for a refresh token safely.",
    )
    parser.add_argument(
        "--env-file",
        type=Path,
        default=DEFAULT_ENV_PATH,
        help="Target systemd EnvironmentFile path.",
    )
    args = parser.parse_args(argv)

    try:
        result = run_interactive_exchange(env_path=args.env_file)
    except (ValueError, DropboxError) as exc:
        print(
            json.dumps({"status": "error", "detail": str(exc)}, ensure_ascii=True), file=sys.stderr
        )
        return 1

    print(json.dumps(result, ensure_ascii=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
