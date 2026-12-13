"""Tests for SQLite WAL pragmas, migrations, concurrency, rollback, recovery, and event_key."""

from __future__ import annotations

import sqlite3
import threading
from datetime import datetime, timezone
from pathlib import Path

import pytest

from conftest import FakeDropboxClient
from dropbox_sync.config import SyncSettings
from dropbox_sync.db import SyncStore
from dropbox_sync.models import ProcessingEvent
from dropbox_sync.worker import SyncWorker


def test_sqlite_wal_pragmas_and_idempotent_migrations(
    test_settings: SyncSettings,
    sync_store: SyncStore,
) -> None:
    with sync_store._lock:  # noqa: SLF001
        journal_mode = sync_store._conn.execute("PRAGMA journal_mode;").fetchone()[0]  # noqa: SLF001
        busy_timeout = sync_store._conn.execute("PRAGMA busy_timeout;").fetchone()[0]  # noqa: SLF001
        foreign_keys = sync_store._conn.execute("PRAGMA foreign_keys;").fetchone()[0]  # noqa: SLF001

    assert str(journal_mode).lower() == "wal"
    assert int(busy_timeout) == 5000
    assert int(foreign_keys) == 1

    migrations_first = sync_store.get_applied_migrations()
    assert len(migrations_first) == 5
    assert [(m[0], m[1]) for m in migrations_first] == [
        (1, "initial_dropbox_sync_schema"),
        (2, "add_incident_key_idempotency"),
        (3, "add_github_outbox"),
        (4, "add_watchdog_alert_state"),
        (5, "add_master_profile_outbox"),
    ]

    # Re-opening a second SyncStore against the same SQLite DB must be idempotent.
    second_store = SyncStore(
        test_settings.db_path,
        folder_prefix=test_settings.dropbox_folder_prefix,
    )
    try:
        migrations_second = second_store.get_applied_migrations()
        assert migrations_second == migrations_first
        assert second_store.ping() is True
    finally:
        second_store.close()


def test_sqlite_concurrent_access_without_locking_errors(tmp_path: Path) -> None:
    db_path = tmp_path / "concurrent.sqlite3"
    store_a = SyncStore(db_path)
    store_b = SyncStore(db_path)
    errors: list[Exception] = []

    def writer(store: SyncStore, prefix: str, count: int) -> None:
        try:
            for idx in range(count):
                store.enqueue_webhook_job(
                    f"{prefix}-{idx}",
                    [f"dbid:{prefix}"],
                    f"sha-{prefix}-{idx}",
                )
        except Exception as exc:  # pragma: no cover - captured for assertion
            errors.append(exc)

    def reader(store: SyncStore, count: int) -> None:
        try:
            for _ in range(count):
                _ = store.count_pending_jobs()
                _ = store.get_sync_state()
        except Exception as exc:  # pragma: no cover - captured for assertion
            errors.append(exc)

    threads = [
        threading.Thread(target=writer, args=(store_a, "thread-a", 20)),
        threading.Thread(target=writer, args=(store_b, "thread-b", 20)),
        threading.Thread(target=reader, args=(store_a, 20)),
        threading.Thread(target=reader, args=(store_b, 20)),
    ]
    try:
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=10.0)
            assert not t.is_alive()
        assert errors == []
        assert len(store_a.list_jobs()) == 40
    finally:
        store_a.close()
        store_b.close()


def test_explicit_transaction_rollback_on_failure(sync_store: SyncStore) -> None:
    sync_store.enqueue_webhook_job("pre-existing", ["dbid:1"], "sha-pre")
    initial_count = len(sync_store.list_jobs())

    with pytest.raises(RuntimeError, match="forced failure"):
        with sync_store._transaction() as conn:  # noqa: SLF001
            conn.execute(
                """
                INSERT INTO webhook_jobs (
                    delivery_key, account_ids_json, payload_sha256, status,
                    attempts, next_run_at, locked_at, last_error, created_at, updated_at
                ) VALUES (
                    'rolled-back-key', '["dbid:1"]', 'sha-rb', 'pending',
                    0, '2026-12-12T00:00:00+00:00', NULL, NULL,
                    '2026-12-12T00:00:00+00:00', '2026-12-12T00:00:00+00:00'
                );
                """
            )
            raise RuntimeError("forced failure")

    assert len(sync_store.list_jobs()) == initial_count
    assert all(j.delivery_key != "rolled-back-key" for j in sync_store.list_jobs())


def test_foreign_keys_enforced(sync_store: SyncStore) -> None:
    now_iso = datetime.now(timezone.utc).isoformat()
    with pytest.raises(sqlite3.IntegrityError):
        with sync_store._transaction() as conn:  # noqa: SLF001
            conn.execute(
                """
                INSERT INTO processing_events (
                    event_key, job_id, event_type, path_lower, file_id, rev, content_hash,
                    status, item_id, sanitized_payload_json, error_code, created_at
                ) VALUES (
                    'fk-test-key', 999999, 'progress_update', '/documents/progress updates/a.md',
                    'id:1', 'rev1', 'hash1', 'processed', 'item-1', NULL, NULL, ?
                );
                """,
                (now_iso,),
            )


def test_interrupted_processing_job_recovered_after_worker_restart(
    test_settings: SyncSettings,
    sync_store: SyncStore,
    fake_client: FakeDropboxClient,
) -> None:
    job, created = sync_store.enqueue_webhook_job("interrupted-deliv", ["dbid:1"], "sha-int")
    assert created is True
    claimed = sync_store.claim_next_pending_job()
    assert claimed is not None
    assert claimed.id == job.id
    assert claimed.status == "processing"
    assert sync_store.claim_next_pending_job() is None

    restarted_worker = SyncWorker(
        settings=test_settings,
        store=sync_store,
        client=fake_client,
    )
    recovered = restarted_worker.recover_interrupted_jobs()
    assert recovered == 1

    reloaded = sync_store.get_job(job.id)
    assert reloaded is not None
    assert reloaded.status == "pending"
    assert reloaded.locked_at is None

    reclaimed = sync_store.claim_next_pending_job()
    assert reclaimed is not None
    assert reclaimed.id == job.id


def test_idempotent_event_persistence_on_event_key(sync_store: SyncStore) -> None:
    now = datetime.now(timezone.utc)
    event = ProcessingEvent(
        event_key="id:1:rev-1:progress_update:/documents/progress updates/day1.md:",
        event_type="progress_update",
        path_lower="/documents/progress updates/day1.md",
        file_id="id:1",
        rev="rev-1",
        content_hash="hash-1",
        status="processed",
        item_id="m1-day1",
        sanitized_payload_json='{"item_id":"m1-day1"}',
        created_at=now,
    )
    duplicate_event = event.model_copy(update={"item_id": "m1-day1-duplicate-attempt"})

    sync_store.commit_sync_batch(processing_events=[event], now=now)
    sync_store.commit_sync_batch(processing_events=[duplicate_event], now=now)

    stored = sync_store.list_processing_events()
    assert len(stored) == 1
    assert stored[0].event_key == event.event_key
    assert stored[0].item_id == "m1-day1"
