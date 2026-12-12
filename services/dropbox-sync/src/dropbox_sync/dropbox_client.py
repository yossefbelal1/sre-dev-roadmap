"""Typed Dropbox API v2 client protocol and httpx implementation."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any, Protocol, runtime_checkable

import httpx

from dropbox_sync.models import DropboxEntry, DropboxListFolderResult

DROPBOX_API_BASE = "https://api.dropboxapi.com"
DROPBOX_CONTENT_BASE = "https://content.dropboxapi.com"


class DropboxError(Exception):
    """Base error for Dropbox API interactions."""


class DropboxAuthError(DropboxError):
    """Raised on 401/403 authentication or authorization failures."""


class DropboxInvalidCursorError(DropboxError):
    """Raised when Dropbox rejects a list_folder cursor (409 reset)."""


class DropboxNotFoundError(DropboxError):
    """Raised when a requested Dropbox path does not exist."""


class DropboxTransientError(DropboxError):
    """Raised on transient 429/5xx/network failures eligible for retry."""

    def __init__(self, message: str, *, retry_after: float | None = None) -> None:
        super().__init__(message)
        self.retry_after = retry_after


@runtime_checkable
class DropboxClient(Protocol):
    """Abstract interface for Dropbox folder listing and file downloads."""

    async def list_folder(
        self,
        path: str,
        *,
        recursive: bool = True,
        include_deleted: bool = True,
    ) -> DropboxListFolderResult:
        """List a Dropbox folder and return entries plus cursor."""
        ...

    async def list_folder_continue(self, cursor: str) -> DropboxListFolderResult:
        """Continue paginated/delta Dropbox listing from a stored cursor."""
        ...

    async def download_file(self, path: str) -> bytes:
        """Download raw file bytes from Dropbox."""
        ...


def _normalize_dropbox_api_path(path: str) -> str:
    stripped = path.strip()
    if not stripped or stripped == "/":
        return ""
    if not stripped.startswith("/"):
        stripped = f"/{stripped}"
    return stripped.rstrip("/")


def _parse_server_modified(raw: Any) -> datetime | None:
    if not isinstance(raw, str) or not raw:
        return None
    normalized = raw.replace("Z", "+00:00")
    dt = datetime.fromisoformat(normalized)
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _parse_entry(raw: dict[str, Any]) -> DropboxEntry:
    tag = str(raw.get(".tag", ""))
    if tag not in {"file", "folder", "deleted"}:
        raise DropboxError(f"Unsupported Dropbox entry tag: {tag!r}")
    path_lower = str(raw.get("path_lower") or str(raw.get("path_display", "")).lower())
    path_display = str(raw.get("path_display") or path_lower)
    name = str(raw.get("name") or path_display.rsplit("/", 1)[-1])
    size_val = raw.get("size")
    size = int(size_val) if isinstance(size_val, int) and not isinstance(size_val, bool) else None
    return DropboxEntry(
        entry_type=tag,  # type: ignore[arg-type]
        name=name,
        path_lower=path_lower,
        path_display=path_display,
        file_id=str(raw["id"]) if raw.get("id") is not None else None,
        rev=str(raw["rev"]) if raw.get("rev") is not None else None,
        content_hash=str(raw["content_hash"]) if raw.get("content_hash") is not None else None,
        size=size,
        server_modified=_parse_server_modified(raw.get("server_modified")),
    )


def _extract_error_tag_and_summary(response: httpx.Response) -> tuple[str, str]:
    try:
        payload = response.json()
    except ValueError:
        return "", ""
    if not isinstance(payload, dict):
        return "", ""
    summary = str(payload.get("error_summary", ""))
    err_obj = payload.get("error")
    tag = str(err_obj.get(".tag", "")) if isinstance(err_obj, dict) else ""
    return tag, summary


def _parse_retry_after(response: httpx.Response) -> float | None:
    raw = response.headers.get("Retry-After")
    if not raw:
        return None
    try:
        value = float(raw)
        return value if value >= 0 else None
    except ValueError:
        return None


class HttpxDropboxClient:
    """Async Dropbox API v2 client backed by httpx.AsyncClient."""

    def __init__(
        self,
        access_token: str,
        *,
        http_client: httpx.AsyncClient | None = None,
        timeout_seconds: float = 30.0,
    ) -> None:
        self._access_token = access_token.strip()
        self._owns_client = http_client is None
        self._client = http_client or httpx.AsyncClient(timeout=timeout_seconds)

    async def aclose(self) -> None:
        """Close the underlying httpx client if owned by this instance."""
        if self._owns_client:
            await self._client.aclose()

    def _auth_headers(self) -> dict[str, str]:
        if not self._access_token:
            raise DropboxAuthError("DROPBOX_ACCESS_TOKEN is not configured.")
        return {"Authorization": f"Bearer {self._access_token}"}

    def _raise_for_response(self, response: httpx.Response, *, endpoint: str) -> None:
        status = response.status_code
        if 200 <= status < 300:
            return
        if status == 401:
            raise DropboxAuthError(f"Dropbox authentication failed at {endpoint} (status=401).")
        if status == 403:
            _tag, summary = _extract_error_tag_and_summary(response)
            if "missing_scope" in summary:
                raise DropboxError(f"Dropbox missing required scope at {endpoint}: {summary}.")
            raise DropboxAuthError(f"Dropbox authorization failed at {endpoint} (status=403).")
        if status == 429:
            raise DropboxTransientError(
                f"Dropbox rate limited at {endpoint} (status=429).",
                retry_after=_parse_retry_after(response),
            )
        if status >= 500:
            raise DropboxTransientError(
                f"Dropbox server error at {endpoint} (status={status}).",
                retry_after=_parse_retry_after(response),
            )
        if status == 409:
            tag, summary = _extract_error_tag_and_summary(response)
            if tag == "reset" or "reset" in summary:
                raise DropboxInvalidCursorError(
                    f"Dropbox cursor reset required at {endpoint}: {summary or tag}."
                )
            if "not_found" in summary or tag == "path":
                raise DropboxNotFoundError(
                    f"Dropbox path not found at {endpoint}: {summary or tag}."
                )
            raise DropboxError(f"Dropbox conflict at {endpoint}: {summary or tag or '409'}.")
        raise DropboxError(f"Dropbox API request failed at {endpoint} (status={status}).")

    async def _post_rpc(self, path: str, body: dict[str, Any]) -> dict[str, Any]:
        headers = {
            **self._auth_headers(),
            "Content-Type": "application/json",
        }
        try:
            response = await self._client.post(
                f"{DROPBOX_API_BASE}{path}",
                headers=headers,
                json=body,
            )
        except (httpx.TimeoutException, httpx.TransportError) as exc:
            raise DropboxTransientError(f"Network error calling Dropbox {path}.") from exc

        self._raise_for_response(response, endpoint=path)
        data = response.json()
        if not isinstance(data, dict):
            raise DropboxError(f"Unexpected non-object JSON from Dropbox {path}.")
        return data

    async def list_folder(
        self,
        path: str,
        *,
        recursive: bool = True,
        include_deleted: bool = True,
    ) -> DropboxListFolderResult:
        """Call Dropbox /2/files/list_folder."""
        payload = await self._post_rpc(
            "/2/files/list_folder",
            {
                "path": _normalize_dropbox_api_path(path),
                "recursive": recursive,
                "include_deleted": include_deleted,
            },
        )
        raw_entries = payload.get("entries", [])
        if not isinstance(raw_entries, list):
            raise DropboxError("Dropbox list_folder response missing entries list.")
        return DropboxListFolderResult(
            entries=[_parse_entry(item) for item in raw_entries if isinstance(item, dict)],
            cursor=str(payload["cursor"]),
            has_more=bool(payload.get("has_more", False)),
        )

    async def list_folder_continue(self, cursor: str) -> DropboxListFolderResult:
        """Call Dropbox /2/files/list_folder/continue."""
        if not cursor:
            raise DropboxInvalidCursorError("Cursor must not be empty.")
        payload = await self._post_rpc(
            "/2/files/list_folder/continue",
            {"cursor": cursor},
        )
        raw_entries = payload.get("entries", [])
        if not isinstance(raw_entries, list):
            raise DropboxError("Dropbox list_folder/continue response missing entries list.")
        return DropboxListFolderResult(
            entries=[_parse_entry(item) for item in raw_entries if isinstance(item, dict)],
            cursor=str(payload["cursor"]),
            has_more=bool(payload.get("has_more", False)),
        )

    async def download_file(self, path: str) -> bytes:
        """Call Dropbox /2/files/download and return raw bytes."""
        normalized_path = _normalize_dropbox_api_path(path)
        if not normalized_path:
            raise DropboxNotFoundError("Cannot download empty Dropbox path.")
        headers = {
            **self._auth_headers(),
            "Dropbox-API-Arg": json.dumps({"path": normalized_path}, ensure_ascii=True),
        }
        try:
            response = await self._client.post(
                f"{DROPBOX_CONTENT_BASE}/2/files/download",
                headers=headers,
            )
        except (httpx.TimeoutException, httpx.TransportError) as exc:
            raise DropboxTransientError("Network error downloading Dropbox file.") from exc

        self._raise_for_response(response, endpoint="/2/files/download")
        return response.content

    async def get_current_account(self) -> dict[str, str]:
        """Call Dropbox /2/users/get_current_account (requires account_info.read)."""
        payload = await self._post_rpc("/2/users/get_current_account", {})
        name_obj = payload.get("name")
        display_name = str(name_obj.get("display_name", "")) if isinstance(name_obj, dict) else ""
        return {
            "account_id": str(payload.get("account_id", "")),
            "display_name": display_name,
            "email_verified": str(bool(payload.get("email_verified", False))).lower(),
        }
