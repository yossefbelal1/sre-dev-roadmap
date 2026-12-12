"""Shared pytest fixtures and mocked Dropbox client utilities."""

from __future__ import annotations

import hashlib
import hmac
from collections.abc import AsyncIterator, Iterator
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import httpx
import pytest
from fastapi import FastAPI

from dropbox_sync.app import create_app
from dropbox_sync.config import DEFAULT_FOLDER_PREFIX, SyncSettings
from dropbox_sync.db import SyncStore
from dropbox_sync.dropbox_client import DropboxNotFoundError
from dropbox_sync.models import DropboxEntry, DropboxEntryType, DropboxListFolderResult
from dropbox_sync.worker import SyncWorker

TEST_APP_SECRET = "unit-test-dropbox-app-secret-012345"
TEST_ACCESS_TOKEN = "unit-test-dropbox-access-token-012345"
TEST_REBASELINE_SECRET = "unit-test-rebaseline-secret-0123456789"


def sign_dropbox_body(raw_body: bytes, secret: str = TEST_APP_SECRET) -> str:
    """Compute a valid lowercase hex X-Dropbox-Signature header value."""
    return hmac.new(secret.encode("utf-8"), raw_body, hashlib.sha256).hexdigest()


def make_entry(
    path_display: str,
    *,
    entry_type: DropboxEntryType = "file",
    file_id: str | None = "id:file-001",
    rev: str | None = "rev-001",
    content_hash: str | None = "hash-001",
    size: int | None = 128,
    server_modified: datetime | None = None,
) -> DropboxEntry:
    """Construct a normalized DropboxEntry for tests."""
    normalized_display = path_display if path_display.startswith("/") else f"/{path_display}"
    path_lower = normalized_display.lower()
    name = normalized_display.rsplit("/", 1)[-1]
    if entry_type != "file":
        return DropboxEntry(
            entry_type=entry_type,
            name=name,
            path_lower=path_lower,
            path_display=normalized_display,
        )
    return DropboxEntry(
        entry_type="file",
        name=name,
        path_lower=path_lower,
        path_display=normalized_display,
        file_id=file_id,
        rev=rev,
        content_hash=content_hash,
        size=size,
        server_modified=server_modified or datetime(2026, 12, 12, 12, 0, 0, tzinfo=timezone.utc),
    )


@dataclass
class FakeDropboxClient:
    """Deterministic in-memory mock implementing the DropboxClient protocol."""

    list_folder_responses: list[DropboxListFolderResult | Exception] = field(default_factory=list)
    continue_responses: list[DropboxListFolderResult | Exception] = field(default_factory=list)
    files: dict[str, bytes] = field(default_factory=dict)
    calls: list[tuple[str, Any]] = field(default_factory=list)
    closed: bool = False

    def set_file(self, path: str, content: bytes) -> None:
        normalized = path if path.startswith("/") else f"/{path}"
        self.files[normalized.lower()] = content

    async def list_folder(
        self,
        path: str,
        *,
        recursive: bool = True,
        include_deleted: bool = True,
    ) -> DropboxListFolderResult:
        self.calls.append(
            (
                "list_folder",
                {"path": path, "recursive": recursive, "include_deleted": include_deleted},
            )
        )
        if not self.list_folder_responses:
            return DropboxListFolderResult(entries=[], cursor="cursor-empty", has_more=False)
        outcome = self.list_folder_responses.pop(0)
        if isinstance(outcome, Exception):
            raise outcome
        return outcome

    async def list_folder_continue(self, cursor: str) -> DropboxListFolderResult:
        self.calls.append(("list_folder_continue", {"cursor": cursor}))
        if not self.continue_responses:
            return DropboxListFolderResult(entries=[], cursor=cursor, has_more=False)
        outcome = self.continue_responses.pop(0)
        if isinstance(outcome, Exception):
            raise outcome
        return outcome

    async def download_file(self, path: str) -> bytes:
        normalized = (path if path.startswith("/") else f"/{path}").lower()
        self.calls.append(("download_file", {"path": normalized}))
        if normalized not in self.files:
            raise DropboxNotFoundError(f"Mock file not found: {normalized}")
        return self.files[normalized]

    async def aclose(self) -> None:
        self.closed = True


@pytest.fixture
def test_settings(tmp_path: Path) -> SyncSettings:
    """Provide isolated test SyncSettings backed by a temporary SQLite path."""
    db_file = tmp_path / "dropbox_sync_test.sqlite3"
    return SyncSettings(
        dropbox_app_secret=TEST_APP_SECRET,
        dropbox_access_token=TEST_ACCESS_TOKEN,
        dropbox_folder_prefix=DEFAULT_FOLDER_PREFIX,
        dropbox_db_path=str(db_file),
        dropbox_webhook_max_bytes=4096,
        dropbox_worker_poll_seconds=0.1,
        dropbox_rebaseline_secret=TEST_REBASELINE_SECRET,
        max_markdown_bytes=2048,
        log_level="INFO",
    )


@pytest.fixture
def sync_store(test_settings: SyncSettings) -> Iterator[SyncStore]:
    """Provide an initialized file-backed SyncStore and close it cleanly."""
    store = SyncStore(
        test_settings.db_path,
        folder_prefix=test_settings.dropbox_folder_prefix,
    )
    try:
        yield store
    finally:
        store.close()


@pytest.fixture
def fake_client() -> FakeDropboxClient:
    """Provide a fresh FakeDropboxClient instance."""
    return FakeDropboxClient()


@pytest.fixture
def sync_worker(
    test_settings: SyncSettings,
    sync_store: SyncStore,
    fake_client: FakeDropboxClient,
) -> SyncWorker:
    """Provide a SyncWorker wired to the test store and mocked Dropbox client."""
    return SyncWorker(
        settings=test_settings,
        store=sync_store,
        client=fake_client,
        base_backoff_seconds=0.2,
        max_backoff_seconds=2.0,
        max_attempts=3,
    )


@pytest.fixture
def webhook_app(
    test_settings: SyncSettings,
    sync_store: SyncStore,
    fake_client: FakeDropboxClient,
    sync_worker: SyncWorker,
) -> FastAPI:
    """Provide a FastAPI app with worker loop disabled for deterministic HTTP tests."""
    return create_app(
        settings=test_settings,
        store=sync_store,
        client=fake_client,
        worker=sync_worker,
        start_worker=False,
    )


@pytest.fixture
async def http_client(webhook_app: FastAPI) -> AsyncIterator[httpx.AsyncClient]:
    """Provide an async HTTPX client wired to the FastAPI ASGI app."""
    transport = httpx.ASGITransport(app=webhook_app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        yield client
