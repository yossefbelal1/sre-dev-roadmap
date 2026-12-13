"""Tests for transactional GitHub Actions outbox, dispatcher retries, and idempotency."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import httpx

from conftest import FakeDropboxClient, make_entry
from dropbox_sync.config import SyncSettings
from dropbox_sync.db import SyncStore
from dropbox_sync.dropbox_client import DropboxInvalidCursorError
from dropbox_sync.github_dispatcher import (
    GitHubPermanentDispatchError,
    GitHubTransientDispatchError,
    HttpxGitHubDispatcher,
)
from dropbox_sync.integrity import initialize_baseline
from dropbox_sync.models import DropboxListFolderResult, GitHubOutboxItem
from dropbox_sync.worker import SyncWorker


@dataclass
class FakeGitHubDispatcher:
    """In-memory mock GitHub workflow dispatcher."""

    outcomes: list[Exception | None] = field(default_factory=list)
    dispatched_items: list[GitHubOutboxItem] = field(default_factory=list)

    async def dispatch_progress_update(self, item: GitHubOutboxItem) -> None:
        if self.outcomes:
            outcome = self.outcomes.pop(0)
            if outcome is not None:
                raise outcome
        self.dispatched_items.append(item)


def _progress_md(
    item_id: str,
    summary: str,
    *,
    status: str = "In Progress",
    evidence_url: str | None = None,
    confirm_completed: bool | None = None,
) -> bytes:
    lines = [
        "---",
        f"item_id: {item_id}",
        f"status: {status}",
        "updated_at: 2026-12-12",
        f"summary: {summary}",
    ]
    if evidence_url is not None:
        lines.append(f"evidence_url: {evidence_url}")
    if confirm_completed is not None:
        lines.append(f"confirm_completed: {'true' if confirm_completed else 'false'}")
    lines.extend(["---", "", "Private body never published."])
    return "\n".join(lines).encode("utf-8")


async def _seed_baseline(
    client: FakeDropboxClient,
    store: SyncStore,
    settings: SyncSettings,
    entries: list[tuple[str, str, str, str]] = (),
    *,
    cursor: str = "cursor-init",
) -> None:
    dbx_entries = [
        make_entry(path, file_id=fid, rev=rev, content_hash=hsh) for path, fid, rev, hsh in entries
    ]
    client.list_folder_responses.append(
        DropboxListFolderResult(entries=dbx_entries, cursor=cursor, has_more=False)
    )
    await initialize_baseline(client, store, folder_prefix=settings.dropbox_folder_prefix)
    client.calls.clear()


async def test_accepted_update_enqueues_and_dispatches_once_with_idempotency(
    test_settings: SyncSettings,
    sync_store: SyncStore,
    fake_client: FakeDropboxClient,
) -> None:
    base_path = "/Documents/Progress Updates/2026-12-01-base.md"
    await _seed_baseline(
        fake_client,
        sync_store,
        test_settings,
        entries=[(base_path, "id:base", "rev-b1", "h-b1")],
        cursor="cursor-001",
    )
    # Initial baseline recording must never enqueue outbox dispatches.
    assert sync_store.list_outbox_items() == []

    new_path = "/Documents/Progress Updates/2026-12-12-m2.md"
    fake_client.set_file(
        new_path,
        _progress_md(
            "module-02",
            "Completed Module 2 Linux permissions and verified lab evidence.",
            status="Completed",
            evidence_url="https://github.com/yossefbelal1/Hivebox/pull/12",
            confirm_completed=True,
        ),
    )

    fake_client.continue_responses.append(
        DropboxListFolderResult(
            entries=[make_entry(new_path, file_id="id:new", rev="rev-n1", content_hash="h-n1")],
            cursor="cursor-002",
            has_more=False,
        )
    )
    # Tampered historical edit in next job must NOT enter github_outbox.
    fake_client.continue_responses.append(
        DropboxListFolderResult(
            entries=[make_entry(base_path, file_id="id:base", rev="rev-b2", content_hash="h-b2")],
            cursor="cursor-003",
            has_more=False,
        )
    )

    dispatcher = FakeGitHubDispatcher()
    worker = SyncWorker(
        settings=test_settings,
        store=sync_store,
        client=fake_client,
        dispatcher=dispatcher,
    )

    sync_store.enqueue_webhook_job("deliv-1", ["acct:1"], "sha-1")
    assert await worker.run_once() is True

    assert len(dispatcher.dispatched_items) == 1
    dispatched = dispatcher.dispatched_items[0]
    assert dispatched.item_id == "module-02"
    assert dispatched.status == "Completed"
    assert dispatched.evidence_url == "https://github.com/yossefbelal1/Hivebox/pull/12"
    assert dispatched.confirm_completed is True

    rows = sync_store.list_outbox_items()
    assert len(rows) == 1
    assert rows[0].dispatch_state == "dispatched"
    assert rows[0].dispatched_at is not None

    # Second webhook detects historical tamper; quarantined and never added to outbox.
    sync_store.enqueue_webhook_job("deliv-2", ["acct:1"], "sha-2")
    assert await worker.run_once() is True
    assert len(sync_store.list_incidents()) == 1
    assert len(sync_store.list_outbox_items()) == 1
    assert len(dispatcher.dispatched_items) == 1

    # Invalid cursor re-scan sees the same new_path rev; outbox deduplicates by event_key.
    fake_client.continue_responses.append(DropboxInvalidCursorError("cursor expired"))
    fake_client.list_folder_responses.append(
        DropboxListFolderResult(
            entries=[
                make_entry(base_path, file_id="id:base", rev="rev-b1", content_hash="h-b1"),
                make_entry(new_path, file_id="id:new", rev="rev-n1", content_hash="h-n1"),
            ],
            cursor="cursor-fresh",
            has_more=False,
        )
    )
    sync_store.enqueue_webhook_job("deliv-3", ["acct:1"], "sha-3")
    assert await worker.run_once() is True
    assert len(sync_store.list_outbox_items()) == 1
    assert len(dispatcher.dispatched_items) == 1


async def test_outbox_retries_transient_error_and_recovers_after_restart(
    tmp_path: Path,
    fake_client: FakeDropboxClient,
) -> None:
    db_file = tmp_path / "restart.sqlite3"
    settings = SyncSettings(
        dropbox_app_secret="test-secret-0123456789",
        dropbox_access_token="test-token-0123456789",
        dropbox_db_path=str(db_file),
        github_token="ghp_" + "testSecretValueNeverLogged12345",
    )
    store1 = SyncStore(db_file, folder_prefix=settings.dropbox_folder_prefix)
    await _seed_baseline(fake_client, store1, settings, cursor="cursor-r0")

    p1 = "/Documents/Progress Updates/2026-12-12-retry.md"
    fake_client.set_file(
        p1,
        _progress_md("hivebox-phase-3", "Started HiveBox REST API endpoints."),
    )
    fake_client.continue_responses.append(
        DropboxListFolderResult(
            entries=[make_entry(p1, file_id="id:r1", rev="rev-r1", content_hash="h-r1")],
            cursor="cursor-r1",
            has_more=False,
        )
    )

    failing_dispatcher = FakeGitHubDispatcher(
        outcomes=[GitHubTransientDispatchError("GitHub rate limited gh_secret", retry_after=0.1)]
    )
    worker1 = SyncWorker(
        settings=settings,
        store=store1,
        client=fake_client,
        dispatcher=failing_dispatcher,
    )
    store1.enqueue_webhook_job("deliv-retry", ["acct:1"], "sha-r")
    assert await worker1.run_once() is True

    pending_rows = store1.list_outbox_items(dispatch_state="pending")
    assert len(pending_rows) == 1
    assert pending_rows[0].attempts == 1
    assert pending_rows[0].last_error is not None
    store1.close()

    # Simulate restart with fresh store draining pending outbox without Dropbox calls.
    store2 = SyncStore(db_file, folder_prefix=settings.dropbox_folder_prefix)
    try:
        recovering_dispatcher = FakeGitHubDispatcher()
        worker2 = SyncWorker(
            settings=settings,
            store=store2,
            client=fake_client,
            dispatcher=recovering_dispatcher,
        )
        # Force due time to immediate past for deterministic verification
        item_id = store2.list_outbox_items()[0].id
        with store2._transaction() as conn:
            conn.execute(
                "UPDATE github_outbox SET next_attempt_at = ? WHERE id = ?;",
                ("2020-01-01T00:00:00+00:00", item_id),
            )
        drained = await worker2.dispatch_outbox_once()
        assert drained == 1
        assert len(recovering_dispatcher.dispatched_items) == 1
        assert store2.count_pending_outbox() == 0
        assert store2.list_outbox_items()[0].dispatch_state == "dispatched"
    finally:
        store2.close()


async def test_outbox_dead_letters_permanent_422_and_httpx_dispatcher_contract(
    test_settings: SyncSettings,
    sync_store: SyncStore,
    fake_client: FakeDropboxClient,
) -> None:
    captured: list[dict[str, Any]] = []

    def _handler(request: httpx.Request) -> httpx.Response:
        captured.append(
            {
                "url": str(request.url),
                "auth": request.headers.get("Authorization"),
                "body": json.loads(request.content.decode("utf-8")),
            }
        )
        if len(captured) == 1:
            return httpx.Response(204)
        return httpx.Response(422, json={"message": "Invalid input"})

    test_gh_token = "ghp_" + "MockToken98765432100000000"
    transport = httpx.MockTransport(_handler)
    async with httpx.AsyncClient(transport=transport) as http_client:
        dispatcher = HttpxGitHubDispatcher(
            token=test_gh_token,
            repository="yossefbelal1/sre-dev-roadmap",
            workflow_id="update-progress.yml",
            ref="main",
            http_client=http_client,
        )
        sample_item = GitHubOutboxItem(
            id=1,
            event_key="k1",
            item_id="module-02",
            status="In Progress",
            evidence_url=None,
            notes="Started Module 2 lab work.",
            confirm_completed=False,
            dispatch_state="pending",
            attempts=0,
            next_attempt_at=datetime(2026, 12, 12, tzinfo=timezone.utc),
            created_at=datetime(2026, 12, 12, tzinfo=timezone.utc),
            updated_at=datetime(2026, 12, 12, tzinfo=timezone.utc),
        )
        await dispatcher.dispatch_progress_update(sample_item)
        assert len(captured) == 1
        assert captured[0]["url"] == (
            "https://api.github.com/repos/yossefbelal1/sre-dev-roadmap/"
            "actions/workflows/update-progress.yml/dispatches"
        )
        assert captured[0]["auth"] == f"Bearer {test_gh_token}"
        assert captured[0]["body"] == {
            "ref": "main",
            "inputs": {
                "item_id": "module-02",
                "status": "In Progress",
                "evidence_url": "",
                "notes": "Started Module 2 lab work.",
                "confirm_completed": "false",
                "dry_run": "false",
            },
        }

        try:
            await dispatcher.dispatch_progress_update(sample_item)
            raise AssertionError("Expected GitHubPermanentDispatchError")
        except GitHubPermanentDispatchError:
            pass

    # Verify worker moves permanent rejection immediately to dead_letter
    await _seed_baseline(fake_client, sync_store, test_settings)
    bad_path = "/Documents/Progress Updates/2026-12-12-bad.md"
    fake_client.set_file(bad_path, _progress_md("unknown-item", "Summary passes local syntax."))
    fake_client.continue_responses.append(
        DropboxListFolderResult(
            entries=[make_entry(bad_path, file_id="id:u1", rev="rev-u1", content_hash="h-u1")],
            cursor="cursor-u1",
            has_more=False,
        )
    )
    worker = SyncWorker(
        settings=test_settings,
        store=sync_store,
        client=fake_client,
        dispatcher=FakeGitHubDispatcher(outcomes=[GitHubPermanentDispatchError("Rejected 422")]),
    )
    sync_store.enqueue_webhook_job("deliv-perm", ["acct:1"], "sha-perm")
    assert await worker.run_once() is True
    outbox_rows = sync_store.list_outbox_items()
    assert len(outbox_rows) == 1
    assert outbox_rows[0].dispatch_state == "dead_letter"
    assert outbox_rows[0].attempts == 1
