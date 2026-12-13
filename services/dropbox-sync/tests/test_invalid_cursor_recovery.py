"""Deterministic regression tests for invalid Dropbox cursor recovery."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from conftest import FakeDropboxClient, make_entry
from dropbox_sync.config import SyncSettings
from dropbox_sync.db import SyncStore
from dropbox_sync.dropbox_client import (
    DropboxInvalidCursorError,
    DropboxNotFoundError,
    DropboxTransientError,
)
from dropbox_sync.integrity import initialize_baseline
from dropbox_sync.models import DropboxListFolderResult
from dropbox_sync.worker import SyncWorker


def _valid_md(item_id: str, summary: str, *, status: str = "Completed") -> bytes:
    extra = (
        "evidence_url: https://github.com/example-org/repo/pull/1\nconfirm_completed: true\n"
        if status == "Completed"
        else ""
    )
    return (
        "---\n"
        f"item_id: {item_id}\n"
        f"status: {status}\n"
        "updated_at: 2026-12-12\n"
        f"summary: {summary}\n"
        f"{extra}"
        "---\n"
        "\nPrivate body text must never be published or logged.\n"
    ).encode()


async def _seed_baseline(
    client: FakeDropboxClient,
    store: SyncStore,
    settings: SyncSettings,
    entries: list[tuple[str, str, str, str]],
    *,
    cursor: str = "cursor-base",
) -> None:
    dbx_entries = [
        make_entry(path, file_id=fid, rev=rev, content_hash=hsh) for path, fid, rev, hsh in entries
    ]
    client.list_folder_responses.append(
        DropboxListFolderResult(entries=dbx_entries, cursor=cursor, has_more=False)
    )
    res = await initialize_baseline(client, store, folder_prefix=settings.dropbox_folder_prefix)
    assert res.initialized is True
    client.calls.clear()


async def test_invalid_cursor_multipage_reconciliation_preserves_baseline(
    test_settings: SyncSettings,
    sync_store: SyncStore,
    fake_client: FakeDropboxClient,
    sync_worker: SyncWorker,
) -> None:
    p_keep = "/Documents/Progress Updates/01_keep.md"
    p_mod = "/Documents/Progress Updates/02_modified.md"
    p_del = "/Documents/Progress Updates/03_deleted.md"
    await _seed_baseline(
        fake_client,
        sync_store,
        test_settings,
        [
            (p_keep, "id:keep", "rev-k1", "hash-k1"),
            (p_mod, "id:mod", "rev-m1", "hash-m1"),
            (p_del, "id:del", "rev-d1", "hash-d1"),
        ],
        cursor="cursor-stale-1",
    )

    p_new_page2 = "/Documents/Progress Updates/04_new_page2.md"
    p_new_page3 = "/Documents/Progress Updates/05_new_page3.md"
    fake_client.set_file(p_new_page2, _valid_md("m2-p2", "Added on recovery page 2."))
    fake_client.set_file(p_new_page3, _valid_md("m2-p3", "Added on recovery page 3."))

    fake_client.continue_responses.append(DropboxInvalidCursorError("cursor reset"))
    fake_client.list_folder_responses.append(
        DropboxListFolderResult(
            entries=[
                make_entry(p_keep, file_id="id:keep", rev="rev-k1", content_hash="hash-k1"),
                make_entry(p_mod, file_id="id:mod", rev="rev-m2", content_hash="hash-m2"),
            ],
            cursor="cursor-rec-p1",
            has_more=True,
        )
    )
    fake_client.continue_responses.extend(
        [
            DropboxListFolderResult(
                entries=[
                    make_entry(p_new_page2, file_id="id:new2", rev="rev-n2", content_hash="hash-n2")
                ],
                cursor="cursor-rec-p2",
                has_more=True,
            ),
            DropboxListFolderResult(
                entries=[
                    make_entry(p_new_page3, file_id="id:new3", rev="rev-n3", content_hash="hash-n3")
                ],
                cursor="cursor-rec-final",
                has_more=False,
            ),
        ]
    )

    job, _ = sync_store.enqueue_webhook_job("deliv-mp", ["dbid:1"], "sha-mp")
    assert await sync_worker.run_once() is True

    assert sync_store.get_cursor() == "cursor-rec-final"
    finished = sync_store.get_job(job.id)
    assert finished is not None and finished.status == "completed"

    keep_row = sync_store.get_tracked_file(p_keep.lower())
    mod_row = sync_store.get_tracked_file(p_mod.lower())
    del_row = sync_store.get_tracked_file(p_del.lower())
    assert keep_row is not None and keep_row.status == "active" and keep_row.rev == "rev-k1"
    assert mod_row is not None and mod_row.status == "quarantined" and mod_row.rev == "rev-m1"
    assert del_row is not None and del_row.status == "quarantined" and del_row.rev == "rev-d1"
    assert sync_store.get_tracked_file(p_new_page2.lower()) is not None
    assert sync_store.get_tracked_file(p_new_page3.lower()) is not None

    incidents = sync_store.list_incidents()
    assert {(i.path_lower, i.incident_type) for i in incidents} == {
        (p_mod.lower(), "historical_modified"),
        (p_del.lower(), "historical_deleted"),
    }


async def test_failure_during_recovery_pagination_does_not_advance_cursor_or_complete_job(
    test_settings: SyncSettings,
    sync_store: SyncStore,
    fake_client: FakeDropboxClient,
    sync_worker: SyncWorker,
) -> None:
    p_base = "/Documents/Progress Updates/base.md"
    await _seed_baseline(
        fake_client,
        sync_store,
        test_settings,
        [(p_base, "id:base", "rev-b1", "hash-b1")],
        cursor="cursor-old-stale",
    )

    p_new = "/Documents/Progress Updates/recovered.md"
    fake_client.set_file(p_new, _valid_md("m2-rec", "Valid update from page 2."))

    # Attempt 1: continue(old) resets -> list_folder p1 has_more -> continue(rec-p1) fails!
    fake_client.continue_responses.extend(
        [
            DropboxInvalidCursorError("expired"),
            DropboxTransientError("upstream 503 during page 2", retry_after=0.5),
            # Attempt 2: continue(old) raises reset again -> full 2-page scan succeeds
            DropboxInvalidCursorError("expired"),
            DropboxListFolderResult(
                entries=[make_entry(p_new, file_id="id:rec", rev="rev-r1", content_hash="h-r1")],
                cursor="cursor-complete-p2",
                has_more=False,
            ),
        ]
    )
    fake_client.list_folder_responses.extend(
        [
            DropboxListFolderResult(
                entries=[
                    make_entry(p_base, file_id="id:base", rev="rev-b1", content_hash="hash-b1")
                ],
                cursor="cursor-rec-incomplete-p1",
                has_more=True,
            ),
            DropboxListFolderResult(
                entries=[
                    make_entry(p_base, file_id="id:base", rev="rev-b1", content_hash="hash-b1")
                ],
                cursor="cursor-rec-retry-p1",
                has_more=True,
            ),
        ]
    )

    job, _ = sync_store.enqueue_webhook_job("deliv-page-fail", ["dbid:1"], "sha-pf")
    assert await sync_worker.run_once() is True

    # Must NOT advance to cursor-rec-incomplete-p1 or mark completed!
    assert sync_store.get_cursor() == "cursor-old-stale"
    pending_job = sync_store.get_job(job.id)
    assert pending_job is not None
    assert pending_job.status == "pending"
    assert pending_job.attempts == 1
    assert sync_store.get_tracked_file(p_new.lower()) is None

    # Advance clock and run retry -> completes cleanly
    past_iso = (datetime.now(timezone.utc) - timedelta(seconds=1)).isoformat()
    with sync_store._transaction() as conn:  # noqa: SLF001
        conn.execute("UPDATE webhook_jobs SET next_run_at = ? WHERE id = ?;", (past_iso, job.id))

    assert await sync_worker.run_once() is True
    assert sync_store.get_cursor() == "cursor-complete-p2"
    done_job = sync_store.get_job(job.id)
    assert done_job is not None and done_job.status == "completed"
    assert sync_store.get_tracked_file(p_new.lower()) is not None


async def test_mid_sync_invalid_cursor_on_page_2_recovers_missing_deletions(
    test_settings: SyncSettings,
    sync_store: SyncStore,
    fake_client: FakeDropboxClient,
    sync_worker: SyncWorker,
) -> None:
    p_base = "/Documents/Progress Updates/base_hist.md"
    await _seed_baseline(
        fake_client,
        sync_store,
        test_settings,
        [(p_base, "id:bh", "rev-bh1", "hash-bh1")],
        cursor="cursor-sync-0",
    )

    p_p1 = "/Documents/Progress Updates/page1_new.md"
    fake_client.set_file(p_p1, _valid_md("m2-p1", "Page 1 valid entry."))

    # Normal sync p1 succeeds (has_more=True), p2 raises InvalidCursor -> triggers recovery!
    fake_client.continue_responses.extend(
        [
            DropboxListFolderResult(
                entries=[make_entry(p_p1, file_id="id:p1", rev="rev-p1", content_hash="h-p1")],
                cursor="cursor-sync-1",
                has_more=True,
            ),
            DropboxInvalidCursorError("cursor invalidated mid-pagination"),
        ]
    )
    # Recovery listing sees p_p1, but p_base is missing (deleted in Dropbox!)
    fake_client.list_folder_responses.append(
        DropboxListFolderResult(
            entries=[make_entry(p_p1, file_id="id:p1", rev="rev-p1", content_hash="h-p1")],
            cursor="cursor-recovered-clean",
            has_more=False,
        )
    )

    job, _ = sync_store.enqueue_webhook_job("deliv-mid-reset", ["dbid:1"], "sha-mr")
    assert await sync_worker.run_once() is True

    assert sync_store.get_cursor() == "cursor-recovered-clean"
    done = sync_store.get_job(job.id)
    assert done is not None and done.status == "completed"
    assert any(
        i.path_lower == p_base.lower() and i.incident_type == "historical_deleted"
        for i in sync_store.list_incidents()
    )
    assert sync_store.get_tracked_file(p_p1.lower()) is not None


async def test_recovery_interrupted_by_process_restart_recovers_consistent_state(
    test_settings: SyncSettings,
    sync_store: SyncStore,
    fake_client: FakeDropboxClient,
) -> None:
    p_base = "/Documents/Progress Updates/base_crash.md"
    await _seed_baseline(
        fake_client,
        sync_store,
        test_settings,
        [(p_base, "id:bc", "rev-bc1", "hash-bc1")],
        cursor="cursor-before-crash",
    )

    class CrashingRecoveryClient(FakeDropboxClient):
        async def list_folder_continue(self, cursor: str) -> DropboxListFolderResult:
            if cursor == "cursor-before-crash":
                raise DropboxInvalidCursorError("stale after outage")
            if cursor == "cursor-crash-p1":
                raise BaseException("simulated process SIGKILL crash mid-recovery")
            return await super().list_folder_continue(cursor)

    crash_client = CrashingRecoveryClient()
    crash_client.list_folder_responses.append(
        DropboxListFolderResult(
            entries=[make_entry(p_base, file_id="id:bc", rev="rev-bc1", content_hash="hash-bc1")],
            cursor="cursor-crash-p1",
            has_more=True,
        )
    )
    worker_a = SyncWorker(settings=test_settings, store=sync_store, client=crash_client)
    job, _ = sync_store.enqueue_webhook_job("deliv-crash", ["dbid:1"], "sha-crash")

    try:
        await worker_a.run_once()
    except BaseException as exc:
        assert "SIGKILL" in str(exc)

    crashed_job = sync_store.get_job(job.id)
    assert crashed_job is not None and crashed_job.status == "processing"
    assert sync_store.get_cursor() == "cursor-before-crash"

    # Restart process with a brand new SyncStore & SyncWorker pointing to the same SQLite DB
    restarted_store = SyncStore(
        test_settings.db_path,
        folder_prefix=test_settings.dropbox_folder_prefix,
    )
    try:
        recovery_client = FakeDropboxClient()
        p_after = "/Documents/Progress Updates/after_restart.md"
        recovery_client.set_file(p_after, _valid_md("m2-restart", "Synced cleanly after crash."))
        recovery_client.continue_responses.append(DropboxInvalidCursorError("stale"))
        recovery_client.list_folder_responses.append(
            DropboxListFolderResult(
                entries=[
                    make_entry(p_base, file_id="id:bc", rev="rev-bc1", content_hash="hash-bc1"),
                    make_entry(p_after, file_id="id:after", rev="rev-a1", content_hash="h-a1"),
                ],
                cursor="cursor-post-restart",
                has_more=False,
            )
        )
        worker_b = SyncWorker(settings=test_settings, store=restarted_store, client=recovery_client)
        assert worker_b.recover_interrupted_jobs() == 1
        assert await worker_b.run_once() is True

        assert restarted_store.get_cursor() == "cursor-post-restart"
        final_job = restarted_store.get_job(job.id)
        assert final_job is not None and final_job.status == "completed"
        assert restarted_store.get_tracked_file(p_after.lower()) is not None
    finally:
        restarted_store.close()


async def test_files_mutated_or_deleted_during_recovery_quarantined_never_forwarded(
    test_settings: SyncSettings,
    sync_store: SyncStore,
    fake_client: FakeDropboxClient,
    sync_worker: SyncWorker,
) -> None:
    await _seed_baseline(fake_client, sync_store, test_settings, [], cursor="cursor-stale-race")

    p_edited = "/Documents/Progress Updates/race_edited.md"
    p_deleted = "/Documents/Progress Updates/race_deleted.md"
    p_vanished = "/Documents/Progress Updates/race_vanished.md"
    p_good = "/Documents/Progress Updates/stable_good.md"

    fake_client.set_file(p_edited, _valid_md("m2-race1", "Valid first revision."))
    fake_client.set_file(p_deleted, _valid_md("m2-race2", "Valid before deleted on page 2."))
    fake_client.set_file(p_good, _valid_md("m2-good", "Clean update appearing during recovery."))

    class VanishingDownloadClient(FakeDropboxClient):
        async def download_file(self, path: str) -> bytes:
            if path.lower() == p_vanished.lower():
                raise DropboxNotFoundError("file vanished mid-download")
            return await super().download_file(path)

    race_client = VanishingDownloadClient()
    race_client.files = dict(fake_client.files)
    race_client.continue_responses.extend(
        [
            DropboxInvalidCursorError("reset"),
            DropboxListFolderResult(
                entries=[
                    # Page 2 modifies race_edited, deletes race_deleted, and keeps stable_good
                    make_entry(p_edited, file_id="id:re", rev="rev-e2", content_hash="hash-e2"),
                    make_entry(p_deleted, entry_type="deleted"),
                ],
                cursor="cursor-after-race",
                has_more=False,
            ),
        ]
    )
    race_client.list_folder_responses.append(
        DropboxListFolderResult(
            entries=[
                make_entry(p_edited, file_id="id:re", rev="rev-e1", content_hash="hash-e1"),
                make_entry(p_deleted, file_id="id:rd", rev="rev-d1", content_hash="hash-d1"),
                make_entry(p_vanished, file_id="id:rv", rev="rev-v1", content_hash="hash-v1"),
                make_entry(p_good, file_id="id:rg", rev="rev-g1", content_hash="hash-g1"),
            ],
            cursor="cursor-race-p1",
            has_more=True,
        )
    )

    worker = SyncWorker(settings=test_settings, store=sync_store, client=race_client)
    job, _ = sync_store.enqueue_webhook_job("deliv-race", ["dbid:1"], "sha-race")
    assert await worker.run_once() is True

    # Job & cursor still finish cleanly rather than crashing on disappeared file!
    assert sync_store.get_cursor() == "cursor-after-race"
    done = sync_store.get_job(job.id)
    assert done is not None and done.status == "completed"

    # Only stable_good may produce a processed progress_update event; quarantined races must not!
    events = sync_store.list_processing_events()
    processed_paths = {ev.path_lower for ev in events if ev.event_type == "progress_update"}
    assert processed_paths == {p_good.lower()}

    rejected_paths = {ev.path_lower for ev in events if ev.event_type == "rejected_update"}
    assert p_vanished.lower() in rejected_paths

    edited_row = sync_store.get_tracked_file(p_edited.lower())
    deleted_row = sync_store.get_tracked_file(p_deleted.lower())
    assert edited_row is not None and edited_row.status == "quarantined"
    assert deleted_row is not None and deleted_row.status == "quarantined"
    assert len(sync_store.list_incidents()) == 2


async def test_repeated_recovery_attempts_are_idempotent_including_alphabetical_renames(
    test_settings: SyncSettings,
    sync_store: SyncStore,
    fake_client: FakeDropboxClient,
    sync_worker: SyncWorker,
) -> None:
    # Renamed target '00_renamed.md' comes alphabetically BEFORE 'z_original.md'!
    p_orig = "/Documents/Progress Updates/z_original.md"
    p_moved = "/Documents/Progress Updates/00_renamed.md"
    p_mod = "/Documents/Progress Updates/m_modified.md"
    p_del = "/Documents/Progress Updates/n_deleted.md"
    await _seed_baseline(
        fake_client,
        sync_store,
        test_settings,
        [
            (p_orig, "id:orig", "rev-o1", "hash-o1"),
            (p_mod, "id:mod", "rev-m1", "hash-m1"),
            (p_del, "id:del", "rev-d1", "hash-d1"),
        ],
        cursor="cursor-base-idem",
    )

    recovery_entries = [
        make_entry(p_moved, file_id="id:orig", rev="rev-o1", content_hash="hash-o1"),
        make_entry(p_mod, file_id="id:mod", rev="rev-m2", content_hash="hash-m2"),
    ]

    for idx in range(1, 4):
        fake_client.continue_responses.append(DropboxInvalidCursorError(f"reset #{idx}"))
        fake_client.list_folder_responses.append(
            DropboxListFolderResult(
                entries=list(recovery_entries),
                cursor=f"cursor-idem-{idx}",
                has_more=False,
            )
        )
        job, _ = sync_store.enqueue_webhook_job(f"deliv-idem-{idx}", ["dbid:1"], f"sha-i-{idx}")
        assert await sync_worker.run_once() is True
        done = sync_store.get_job(job.id)
        assert done is not None and done.status == "completed"

    # Exact 3 incidents once (renamed + modified + deleted) — zero duplicates on repeated runs!
    incidents = sync_store.list_incidents()
    assert len(incidents) == 3
    assert {(i.path_lower, i.incident_type) for i in incidents} == {
        (p_orig.lower(), "historical_renamed"),
        (p_mod.lower(), "historical_modified"),
        (p_del.lower(), "historical_deleted"),
    }
    mod_row = sync_store.get_tracked_file(p_mod.lower())
    assert mod_row is not None and mod_row.rev == "rev-m1" and mod_row.status == "quarantined"
    assert sync_store.get_cursor() == "cursor-idem-3"


async def test_exhausted_recovery_retries_leave_stale_cursor_and_dead_letter_job(
    test_settings: SyncSettings,
    sync_store: SyncStore,
    fake_client: FakeDropboxClient,
) -> None:
    p_base = "/Documents/Progress Updates/hist.md"
    await _seed_baseline(
        fake_client,
        sync_store,
        test_settings,
        [(p_base, "id:h1", "rev-h1", "hash-h1")],
        cursor="cursor-before-exhaustion",
    )

    worker = SyncWorker(
        settings=test_settings,
        store=sync_store,
        client=fake_client,
        base_backoff_seconds=0.1,
        max_attempts=2,
    )
    fake_client.continue_responses.extend(
        [
            DropboxInvalidCursorError("expired 1"),
            DropboxInvalidCursorError("expired 2"),
        ]
    )
    fake_client.list_folder_responses.extend(
        [
            DropboxTransientError("500 during list_folder #1"),
            DropboxTransientError("500 during list_folder #2"),
        ]
    )

    job, _ = sync_store.enqueue_webhook_job("deliv-dead", ["dbid:1"], "sha-dead")
    assert await worker.run_once() is True
    j1 = sync_store.get_job(job.id)
    assert j1 is not None and j1.status == "pending" and j1.attempts == 1
    assert sync_store.get_cursor() == "cursor-before-exhaustion"

    past_iso = (datetime.now(timezone.utc) - timedelta(seconds=1)).isoformat()
    with sync_store._transaction() as conn:  # noqa: SLF001
        conn.execute("UPDATE webhook_jobs SET next_run_at = ? WHERE id = ?;", (past_iso, job.id))

    assert await worker.run_once() is True
    j2 = sync_store.get_job(job.id)
    assert j2 is not None and j2.status == "dead_letter" and j2.attempts == 2
    assert sync_store.get_cursor() == "cursor-before-exhaustion"
