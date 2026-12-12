"""Tests for SyncWorker cursor lifecycle, pagination, recovery, retries, and locking."""

from __future__ import annotations

import asyncio
from datetime import datetime, timedelta, timezone

from conftest import FakeDropboxClient, make_entry
from dropbox_sync.config import SyncSettings
from dropbox_sync.db import SyncStore
from dropbox_sync.dropbox_client import DropboxInvalidCursorError, DropboxTransientError
from dropbox_sync.integrity import initialize_baseline
from dropbox_sync.models import DropboxListFolderResult
from dropbox_sync.worker import SyncWorker


def _valid_md(item_id: str, summary: str) -> bytes:
    return (
        "---\n"
        f"item_id: {item_id}\n"
        "status: Completed\n"
        "updated_at: 2026-12-12\n"
        f"summary: {summary}\n"
        "evidence_url: https://github.com/example-org/repo/pull/1\n"
        "confirm_completed: true\n"
        "---\n"
        "\nPrivate details not for publication.\n"
    ).encode()


async def _establish_empty_baseline(
    client: FakeDropboxClient,
    store: SyncStore,
    settings: SyncSettings,
    *,
    cursor: str = "cursor-init",
) -> None:
    client.list_folder_responses.append(
        DropboxListFolderResult(entries=[], cursor=cursor, has_more=False)
    )
    await initialize_baseline(client, store, folder_prefix=settings.dropbox_folder_prefix)
    client.calls.clear()


async def test_initial_cursor_creation_uses_list_folder(
    test_settings: SyncSettings,
    sync_store: SyncStore,
    fake_client: FakeDropboxClient,
    sync_worker: SyncWorker,
) -> None:
    base_path = "/Documents/Progress Updates/base.md"
    fake_client.list_folder_responses.append(
        DropboxListFolderResult(
            entries=[make_entry(base_path, file_id="id:base", rev="rev-b1", content_hash="h-b1")],
            cursor="cursor-initial-001",
            has_more=False,
        )
    )

    init_res = await initialize_baseline(
        fake_client,
        sync_store,
        folder_prefix=test_settings.dropbox_folder_prefix,
    )
    assert init_res.initialized is True
    assert init_res.cursor == "cursor-initial-001"
    assert sync_store.get_cursor() == "cursor-initial-001"
    assert fake_client.calls == [
        (
            "list_folder",
            {
                "path": "/Documents/Progress Updates",
                "recursive": True,
                "include_deleted": False,
            },
        )
    ]

    # When cursor is cleared after baseline exists, SyncWorker uses files/list_folder to re-acquire.
    with sync_store._transaction() as conn:  # noqa: SLF001
        conn.execute("UPDATE sync_state SET cursor = NULL WHERE id = 1;")
    fake_client.calls.clear()
    fake_client.list_folder_responses.append(
        DropboxListFolderResult(
            entries=[make_entry(base_path, file_id="id:base", rev="rev-b1", content_hash="h-b1")],
            cursor="cursor-reacquired-002",
            has_more=False,
        )
    )
    sync_store.enqueue_webhook_job("deliv-init", ["dbid:1"], "sha-init")

    ran = await sync_worker.run_once()
    assert ran is True
    assert sync_store.get_cursor() == "cursor-reacquired-002"
    assert fake_client.calls[0][0] == "list_folder"


async def test_cursor_continuation_and_multipage_pagination(
    test_settings: SyncSettings,
    sync_store: SyncStore,
    fake_client: FakeDropboxClient,
    sync_worker: SyncWorker,
) -> None:
    await _establish_empty_baseline(fake_client, sync_store, test_settings, cursor="cursor-1")

    p1 = "/Documents/Progress Updates/day1.md"
    p2 = "/Documents/Progress Updates/day2.md"
    fake_client.set_file(p1, _valid_md("m1-day1", "Completed module 1 day 1 lab."))
    fake_client.set_file(p2, _valid_md("m1-day2", "Completed module 1 day 2 lab."))

    fake_client.continue_responses.extend(
        [
            DropboxListFolderResult(
                entries=[make_entry(p1, file_id="id:d1", rev="rev-1", content_hash="hash-1")],
                cursor="cursor-2",
                has_more=True,
            ),
            DropboxListFolderResult(
                entries=[make_entry(p2, file_id="id:d2", rev="rev-2", content_hash="hash-2")],
                cursor="cursor-3",
                has_more=False,
            ),
        ]
    )

    job, _ = sync_store.enqueue_webhook_job("deliv-page", ["dbid:1"], "sha-page")
    ran = await sync_worker.run_once()
    assert ran is True

    continue_calls = [c for c in fake_client.calls if c[0] == "list_folder_continue"]
    assert continue_calls == [
        ("list_folder_continue", {"cursor": "cursor-1"}),
        ("list_folder_continue", {"cursor": "cursor-2"}),
    ]
    assert sync_store.get_cursor() == "cursor-3"
    updated_job = sync_store.get_job(job.id)
    assert updated_job is not None
    assert updated_job.status == "completed"
    assert len(sync_store.list_tracked_files()) == 2
    assert len(sync_store.list_processing_events()) == 2


async def test_invalid_cursor_recovery_preserves_existing_baseline(
    test_settings: SyncSettings,
    sync_store: SyncStore,
    fake_client: FakeDropboxClient,
    sync_worker: SyncWorker,
) -> None:
    base_path = "/Documents/Progress Updates/baseline.md"
    base_entry = make_entry(
        base_path, file_id="id:base-1", rev="rev-base", content_hash="hash-base"
    )
    fake_client.list_folder_responses.append(
        DropboxListFolderResult(entries=[base_entry], cursor="cursor-stale", has_more=False)
    )
    await initialize_baseline(
        fake_client,
        sync_store,
        folder_prefix=test_settings.dropbox_folder_prefix,
    )
    baseline_before = sync_store.get_tracked_file(base_path.lower())
    assert baseline_before is not None
    fake_client.calls.clear()

    new_path = "/Documents/Progress Updates/after-reset.md"
    fake_client.set_file(new_path, _valid_md("m2-reset", "Added update during cursor recovery."))
    fake_client.continue_responses.append(DropboxInvalidCursorError("cursor expired/reset"))
    fake_client.list_folder_responses.append(
        DropboxListFolderResult(
            entries=[
                base_entry,
                make_entry(new_path, file_id="id:new-1", rev="rev-new", content_hash="hash-new"),
            ],
            cursor="cursor-fresh-99",
            has_more=False,
        )
    )

    job, _ = sync_store.enqueue_webhook_job("deliv-reset", ["dbid:1"], "sha-reset")
    ran = await sync_worker.run_once()
    assert ran is True

    assert sync_store.get_cursor() == "cursor-fresh-99"
    finished = sync_store.get_job(job.id)
    assert finished is not None
    assert finished.status == "completed"
    assert sync_store.list_incidents() == []

    baseline_after = sync_store.get_tracked_file(base_path.lower())
    assert baseline_after is not None
    assert baseline_after.status == "active"
    assert baseline_after.rev == baseline_before.rev
    assert baseline_after.content_hash == baseline_before.content_hash
    assert baseline_after.baseline_established_at == baseline_before.baseline_established_at
    assert sync_store.get_tracked_file(new_path.lower()) is not None


async def test_transient_api_failure_schedules_retry_with_backoff_and_completes(
    test_settings: SyncSettings,
    sync_store: SyncStore,
    fake_client: FakeDropboxClient,
    sync_worker: SyncWorker,
) -> None:
    await _establish_empty_baseline(fake_client, sync_store, test_settings, cursor="cursor-start")

    p1 = "/Documents/Progress Updates/retry.md"
    fake_client.set_file(p1, _valid_md("m2-retry", "Completed after transient error recovery."))
    fake_client.continue_responses.extend(
        [
            DropboxTransientError("rate limited", retry_after=1.5),
            DropboxListFolderResult(
                entries=[make_entry(p1, file_id="id:retry-1", rev="rev-r1", content_hash="h-r1")],
                cursor="cursor-after-retry",
                has_more=False,
            ),
        ]
    )

    job, _ = sync_store.enqueue_webhook_job("deliv-retry", ["dbid:1"], "sha-retry")
    before = datetime.now(timezone.utc)
    ran_first = await sync_worker.run_once()
    assert ran_first is True

    retried = sync_store.get_job(job.id)
    assert retried is not None
    assert retried.status == "pending"
    assert retried.attempts == 1
    assert retried.next_run_at >= before + timedelta(seconds=1.0)
    assert retried.last_error is not None and "rate limited" in retried.last_error
    assert sync_store.get_cursor() == "cursor-start"

    # Not ready yet before backoff window expires.
    assert await sync_worker.run_once() is False

    # Advance next_run_at to simulate backoff elapsed and complete on retry.
    past_iso = (datetime.now(timezone.utc) - timedelta(seconds=1)).isoformat()
    with sync_store._transaction() as conn:  # noqa: SLF001
        conn.execute("UPDATE webhook_jobs SET next_run_at = ? WHERE id = ?;", (past_iso, job.id))

    ran_second = await sync_worker.run_once()
    assert ran_second is True
    completed = sync_store.get_job(job.id)
    assert completed is not None
    assert completed.status == "completed"
    assert sync_store.get_cursor() == "cursor-after-retry"


async def test_single_worker_non_concurrent_cursor_lock(
    test_settings: SyncSettings,
    sync_store: SyncStore,
) -> None:
    active_calls = 0
    max_concurrent = 0

    class SlowFakeClient(FakeDropboxClient):
        async def list_folder_continue(self, cursor: str) -> DropboxListFolderResult:
            nonlocal active_calls, max_concurrent
            active_calls += 1
            max_concurrent = max(max_concurrent, active_calls)
            try:
                await asyncio.sleep(0.05)
                next_cursor = "cursor-step-2" if cursor == "cursor-step-1" else "cursor-step-3"
                return DropboxListFolderResult(entries=[], cursor=next_cursor, has_more=False)
            finally:
                active_calls -= 1

    slow_client = SlowFakeClient()
    slow_client.list_folder_responses.append(
        DropboxListFolderResult(entries=[], cursor="cursor-step-1", has_more=False)
    )
    await initialize_baseline(
        slow_client,
        sync_store,
        folder_prefix=test_settings.dropbox_folder_prefix,
    )

    worker = SyncWorker(settings=test_settings, store=sync_store, client=slow_client)
    sync_store.enqueue_webhook_job("deliv-lock-1", ["dbid:1"], "sha-1")
    sync_store.enqueue_webhook_job("deliv-lock-2", ["dbid:1"], "sha-2")

    results = await asyncio.gather(worker.run_once(), worker.run_once())
    assert list(results) == [True, True]
    assert max_concurrent == 1
    assert sync_store.get_cursor() == "cursor-step-3"
    assert all(j.status == "completed" for j in sync_store.list_jobs())
