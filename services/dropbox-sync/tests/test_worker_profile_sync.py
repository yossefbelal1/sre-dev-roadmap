"""Integration tests for MasterProfileWriter <-> SyncWorker durable sync and recovery."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from conftest import make_entry
from dropbox_sync.app import create_app
from dropbox_sync.config import SyncSettings
from dropbox_sync.db import SyncStore
from dropbox_sync.dropbox_client import (
    DropboxConflictError,
    DropboxListFolderResult,
    DropboxTransientError,
)
from dropbox_sync.integrity import initialize_baseline
from dropbox_sync.master_profile import (
    INTENDED_MASTER_PROFILE_PATH,
    MasterProfilePathError,
    MasterProfileWriter,
    build_event_key,
    build_event_marker,
    compute_dropbox_content_hash,
)
from dropbox_sync.models import DropboxEntry, GitHubOutboxItem
from dropbox_sync.watchdog import run_watchdog
from dropbox_sync.worker import SyncWorker


@dataclass
class InMemoryDropboxRWClient:
    """Thread/async-safe stateful Dropbox client supporting delta sync and rev-locked uploads."""

    master_profile_path: str = "/Documents/_isolated_test_master_profile.md"
    master_profile_bytes: bytes = (
        b"# Isolated Master Profile\n\n## Baseline History\nInitial line.\n"
    )
    master_profile_rev: str = "rev-mp-1"
    master_profile_file_id: str = "id:mp-isolated-1"

    folder_files: dict[str, bytes] = field(default_factory=dict)
    list_folder_responses: list[DropboxListFolderResult] = field(default_factory=list)
    list_continue_responses: list[DropboxListFolderResult] = field(default_factory=list)

    inject_external_edit_before_uploads: list[bytes] = field(default_factory=list)
    upload_transient_errors: list[Exception] = field(default_factory=list)
    upload_attempts: int = 0
    _rev_seq: int = 1

    async def list_folder(
        self,
        path: str,
        *,
        recursive: bool = True,
        include_deleted: bool = True,
    ) -> DropboxListFolderResult:
        _ = (path, recursive, include_deleted)
        if self.list_folder_responses:
            return self.list_folder_responses.pop(0)
        return DropboxListFolderResult(entries=[], cursor="cursor-empty", has_more=False)

    async def list_folder_continue(self, cursor: str) -> DropboxListFolderResult:
        _ = cursor
        if self.list_continue_responses:
            return self.list_continue_responses.pop(0)
        return DropboxListFolderResult(entries=[], cursor="cursor-noop", has_more=False)

    async def download_file(self, path: str) -> bytes:
        return self.folder_files[path.lower()]

    async def download_file_with_metadata(self, path: str) -> tuple[DropboxEntry, bytes]:
        if path.lower() != self.master_profile_path.lower():
            raise AssertionError(f"Unexpected Master Profile read path: {path!r}")
        entry = DropboxEntry(
            entry_type="file",
            name=Path(self.master_profile_path).name,
            path_lower=self.master_profile_path.lower(),
            path_display=self.master_profile_path,
            file_id=self.master_profile_file_id,
            rev=self.master_profile_rev,
            content_hash=compute_dropbox_content_hash(self.master_profile_bytes),
            size=len(self.master_profile_bytes),
        )
        return entry, self.master_profile_bytes

    async def upload_file(
        self,
        path: str,
        content: bytes,
        *,
        rev: str,
        autorename: bool = False,
        strict_conflict: bool = True,
        mute: bool = True,
    ) -> DropboxEntry:
        _ = (autorename, strict_conflict, mute)
        if path.lower() != self.master_profile_path.lower():
            raise AssertionError(f"Refusing write outside isolated Master Profile path: {path!r}")

        self.upload_attempts += 1
        if self.upload_transient_errors:
            err = self.upload_transient_errors.pop(0)
            if err is not None:
                raise err

        if self.inject_external_edit_before_uploads:
            extra_line = self.inject_external_edit_before_uploads.pop(0)
            self._rev_seq += 1
            self.master_profile_bytes = self.master_profile_bytes + extra_line
            self.master_profile_rev = f"rev-mp-{self._rev_seq}"

        if rev != self.master_profile_rev:
            raise DropboxConflictError(
                f"409 conflict: expected rev={self.master_profile_rev}, got rev={rev}"
            )

        self._rev_seq += 1
        self.master_profile_bytes = content
        self.master_profile_rev = f"rev-mp-{self._rev_seq}"
        return DropboxEntry(
            entry_type="file",
            name=Path(self.master_profile_path).name,
            path_lower=self.master_profile_path.lower(),
            path_display=self.master_profile_path,
            file_id=self.master_profile_file_id,
            rev=self.master_profile_rev,
            content_hash=compute_dropbox_content_hash(self.master_profile_bytes),
            size=len(self.master_profile_bytes),
        )


@dataclass
class RecordingGitHubDispatcher:
    dispatched: list[GitHubOutboxItem] = field(default_factory=list)

    async def dispatch_progress_update(self, item: GitHubOutboxItem) -> None:
        self.dispatched.append(item)


def _progress_md(item_id: str, summary: str, *, status: str = "Studied") -> bytes:
    return (
        "---\n"
        f"item_id: {item_id}\n"
        f"status: {status}\n"
        "updated_at: 2026-12-13\n"
        f"summary: {summary}\n"
        "---\n\n"
        "Private body never uploaded.\n"
    ).encode()


async def _init_isolated_baseline(
    client: InMemoryDropboxRWClient,
    store: SyncStore,
    settings: SyncSettings,
    existing: tuple[tuple[str, bytes, str, str], ...] = (),
) -> None:
    entries: list[DropboxEntry] = []
    for path, content, file_id, rev in existing:
        client.folder_files[path.lower()] = content
        entries.append(
            make_entry(
                path,
                file_id=file_id,
                rev=rev,
                content_hash=compute_dropbox_content_hash(content),
                size=len(content),
            )
        )
    client.list_folder_responses.append(
        DropboxListFolderResult(entries=entries, cursor="cursor-base", has_more=False)
    )
    await initialize_baseline(client, store, folder_prefix=settings.dropbox_folder_prefix)


def test_sync_settings_enforces_exact_master_profile_path_when_configured() -> None:
    default_cfg = SyncSettings.from_env({})
    assert default_cfg.master_profile_enabled is False
    assert default_cfg.dropbox_master_profile_path == ""

    valid_cfg = SyncSettings.from_env(
        {"DROPBOX_MASTER_PROFILE_PATH": "/documents/youssef-kamel-devops-master-profile.md"}
    )
    assert valid_cfg.master_profile_enabled is True
    assert (
        valid_cfg.dropbox_master_profile_path == "/documents/youssef-kamel-devops-master-profile.md"
    )

    for bad_path in (
        "/Documents/wrong-profile.md",
        "/Documents/Private-Learning-Profile.md",
        "/Documents/Progress Updates/2026-12-13-update.md",
        "/Documents/../Youssef-Kamel-DevOps-Master-Profile.md",
    ):
        with pytest.raises(MasterProfilePathError):
            SyncSettings.from_env({"DROPBOX_MASTER_PROFILE_PATH": bad_path})


def test_create_app_wires_master_profile_writer_when_configured(tmp_path: Path) -> None:
    settings = SyncSettings(
        dropbox_db_path=str(tmp_path / "app.sqlite3"),
        dropbox_master_profile_path=INTENDED_MASTER_PROFILE_PATH,
    )
    client = InMemoryDropboxRWClient(master_profile_path=INTENDED_MASTER_PROFILE_PATH)
    app = create_app(settings, client=client, start_worker=False)
    try:
        assert app.state.master_profile_writer is not None
        assert app.state.master_profile_writer.profile_path == INTENDED_MASTER_PROFILE_PATH
        assert app.state.worker._master_profile_writer is app.state.master_profile_writer  # noqa: SLF001
    finally:
        app.state.store.close()


async def test_worker_end_to_end_appends_master_profile_idempotently_and_preserves_history(
    tmp_path: Path,
) -> None:
    isolated_path = "/Documents/_isolated_test_master_profile.md"
    settings = SyncSettings(
        dropbox_db_path=str(tmp_path / "e2e.sqlite3"),
        dropbox_master_profile_path=isolated_path,
        expected_master_profile_path=isolated_path,
    )
    store = SyncStore(settings.db_path, folder_prefix=settings.dropbox_folder_prefix)
    try:
        hist_path = "/Documents/Progress Updates/2026-12-07-historical.md"
        hist_bytes = _progress_md("sec-1-1", "Historical baseline record.")
        client = InMemoryDropboxRWClient(master_profile_path=isolated_path)
        initial_mp_bytes = client.master_profile_bytes
        await _init_isolated_baseline(
            client, store, settings, existing=((hist_path, hist_bytes, "id:hist-1", "rev-h1"),)
        )

        new_path = "/Documents/Progress Updates/2026-12-13-workstream-e-test.md"
        new_bytes = _progress_md("sec-2-1", "Completed isolated integration check.")
        client.folder_files[new_path.lower()] = new_bytes
        client.list_continue_responses.append(
            DropboxListFolderResult(
                entries=[
                    make_entry(
                        new_path,
                        file_id="id:new-1",
                        rev="rev-n1",
                        content_hash=compute_dropbox_content_hash(new_bytes),
                        size=len(new_bytes),
                    )
                ],
                cursor="cursor-2",
                has_more=False,
            )
        )

        dispatcher = RecordingGitHubDispatcher()
        writer = MasterProfileWriter(
            client, profile_path=isolated_path, expected_profile_path=isolated_path
        )
        worker = SyncWorker(
            settings=settings,
            store=store,
            client=client,
            dispatcher=dispatcher,
            master_profile_writer=writer,
        )

        store.enqueue_webhook_job("deliv-1", ["dbid:1"], "sha-1")
        worked = await worker.run_once()
        assert worked is True

        assert len(dispatcher.dispatched) == 1
        assert dispatcher.dispatched[0].item_id == "sec-2-1"

        mp_rows = store.list_master_profile_outbox_items()
        assert len(mp_rows) == 1
        assert mp_rows[0].write_state == "appended"
        assert mp_rows[0].written_rev == "rev-mp-2"
        assert client.master_profile_bytes.startswith(initial_mp_bytes)
        marker = build_event_marker(build_event_key(mp_rows[0].to_sanitized_event()))
        text = client.master_profile_bytes.decode("utf-8")
        assert text.count(marker) == 1
        assert "Completed isolated integration check." in text
        assert "Private body never uploaded." not in text

        # Re-deliver same delta + enqueue duplicate webhook job -> zero duplicate appends.
        client.list_continue_responses.append(
            DropboxListFolderResult(
                entries=[
                    make_entry(
                        new_path,
                        file_id="id:new-1",
                        rev="rev-n1",
                        content_hash=compute_dropbox_content_hash(new_bytes),
                        size=len(new_bytes),
                    )
                ],
                cursor="cursor-3",
                has_more=False,
            )
        )
        store.enqueue_webhook_job("deliv-2", ["dbid:1"], "sha-2")
        await worker.run_once()
        assert len(dispatcher.dispatched) == 1
        assert len(store.list_master_profile_outbox_items()) == 1
        assert client.master_profile_bytes.decode("utf-8").count(marker) == 1
    finally:
        store.close()


async def test_worker_recovers_idempotently_when_crash_happens_after_dropbox_write(
    tmp_path: Path,
) -> None:
    isolated_path = "/Documents/_isolated_crash_recovery.md"
    settings = SyncSettings(
        dropbox_db_path=str(tmp_path / "crash.sqlite3"),
        dropbox_master_profile_path=isolated_path,
        expected_master_profile_path=isolated_path,
    )
    store = SyncStore(settings.db_path, folder_prefix=settings.dropbox_folder_prefix)
    try:
        client = InMemoryDropboxRWClient(master_profile_path=isolated_path)
        await _init_isolated_baseline(client, store, settings)

        new_path = "/Documents/Progress Updates/2026-12-13-crash-test.md"
        new_bytes = _progress_md("sec-2-4", "Linux crash recovery entry.")
        client.folder_files[new_path.lower()] = new_bytes
        client.list_continue_responses.append(
            DropboxListFolderResult(
                entries=[make_entry(new_path, file_id="id:crash-1", rev="rev-c1")],
                cursor="cursor-c2",
                has_more=False,
            )
        )
        store.enqueue_webhook_job("deliv-c1", ["dbid:1"], "sha-c1")

        # Simulate worker ran _execute_job cleanly, uploaded to Dropbox via separate writer,
        # but crashed before mark_master_profile_outbox_written committed in SQLite.
        worker_phase1 = SyncWorker(settings=settings, store=store, client=client)
        assert await worker_phase1.run_once() is True
        pending_row = store.list_master_profile_outbox_items(write_state="pending")[0]

        writer = MasterProfileWriter(
            client, profile_path=isolated_path, expected_profile_path=isolated_path
        )
        direct = await writer.append_progress_event(pending_row.to_sanitized_event())
        assert direct.status == "appended"
        uploads_before_restart = client.upload_attempts

        # New worker after restart drains pending row -> detects marker -> already_recorded.
        restarted_worker = SyncWorker(
            settings=settings,
            store=store,
            client=client,
            master_profile_writer=writer,
        )
        count = await restarted_worker.dispatch_master_profile_once()
        assert count == 1
        assert client.upload_attempts == uploads_before_restart
        row = store.list_master_profile_outbox_items()[0]
        assert row.write_state == "already_recorded"
    finally:
        store.close()


async def test_worker_handles_409_conflicts_retry_exhaustion_and_concurrent_updates(
    tmp_path: Path,
) -> None:
    isolated_path = "/Documents/_isolated_conflict_concurrency.md"
    settings = SyncSettings(
        dropbox_db_path=str(tmp_path / "conflict.sqlite3"),
        dropbox_master_profile_path=isolated_path,
        expected_master_profile_path=isolated_path,
    )
    store = SyncStore(settings.db_path, folder_prefix=settings.dropbox_folder_prefix)
    try:
        client = InMemoryDropboxRWClient(master_profile_path=isolated_path)
        await _init_isolated_baseline(client, store, settings)

        p1 = "/Documents/Progress Updates/2026-12-13-conc-1.md"
        p2 = "/Documents/Progress Updates/2026-12-13-conc-2.md"
        b1 = _progress_md("sec-2-2", "First concurrent progress update.")
        b2 = _progress_md("sec-2-3", "Second concurrent progress update.")
        client.folder_files[p1.lower()] = b1
        client.folder_files[p2.lower()] = b2
        client.list_continue_responses.append(
            DropboxListFolderResult(
                entries=[
                    make_entry(p1, file_id="id:c1", rev="rev-1"),
                    make_entry(p2, file_id="id:c2", rev="rev-2"),
                ],
                cursor="cursor-conc",
                has_more=False,
            )
        )

        # Force 3 consecutive external edits -> first pass (max_conflict_retries=3) raises
        # MasterProfileConflictError and schedules bounded retry cleanly for pass 2.
        client.inject_external_edit_before_uploads = [
            b"\nExternal edit 1\n",
            b"External edit 2\n",
            b"External edit 3\n",
        ]
        writer = MasterProfileWriter(
            client,
            profile_path=isolated_path,
            expected_profile_path=isolated_path,
            max_conflict_retries=3,
        )
        worker = SyncWorker(
            settings=settings,
            store=store,
            client=client,
            master_profile_writer=writer,
            base_backoff_seconds=0.0,
            max_backoff_seconds=0.0,
            max_attempts=3,
        )
        store.enqueue_webhook_job("deliv-conc", ["dbid:1"], "sha-conc")
        await worker.run_once()

        rows_after_pass1 = store.list_master_profile_outbox_items()
        assert len(rows_after_pass1) == 2
        assert rows_after_pass1[0].write_state == "pending"
        assert rows_after_pass1[0].attempts == 1
        assert rows_after_pass1[1].write_state == "appended"

        # Inject one 409 conflict during recovery retry, and call dispatch concurrently!
        client.inject_external_edit_before_uploads = [b"External edit 4\n"]
        results = await asyncio.gather(
            worker.dispatch_master_profile_once(),
            worker.dispatch_master_profile_once(),
        )
        assert sum(results) == 1

        final_rows = store.list_master_profile_outbox_items()
        assert all(r.write_state == "appended" for r in final_rows)
        final_text = client.master_profile_bytes.decode("utf-8")
        for line in ("External edit 1", "External edit 2", "External edit 3", "External edit 4"):
            assert line in final_text
        assert "First concurrent progress update." in final_text
        assert "Second concurrent progress update." in final_text
    finally:
        store.close()


async def test_worker_transient_retry_dead_letter_and_watchdog_visibility(tmp_path: Path) -> None:
    isolated_path = "/Documents/_isolated_retry_dead_letter.md"
    settings = SyncSettings(
        dropbox_db_path=str(tmp_path / "dlq.sqlite3"),
        dropbox_master_profile_path=isolated_path,
        expected_master_profile_path=isolated_path,
    )
    store = SyncStore(settings.db_path, folder_prefix=settings.dropbox_folder_prefix)
    try:
        client = InMemoryDropboxRWClient(master_profile_path=isolated_path)
        await _init_isolated_baseline(client, store, settings)

        p1 = "/Documents/Progress Updates/2026-12-13-transient-fail.md"
        b1 = _progress_md("sec-2-5", "Entry experiencing persistent Dropbox errors.")
        client.folder_files[p1.lower()] = b1
        client.list_continue_responses.append(
            DropboxListFolderResult(
                entries=[make_entry(p1, file_id="id:dl-1", rev="rev-dl1")],
                cursor="cursor-dl",
                has_more=False,
            )
        )

        # Include a fake secret in error text to verify scrub_text redacts it.
        client.upload_transient_errors = [
            DropboxTransientError("503 down app_secret=super-secret-value", retry_after=0.0),
            DropboxTransientError("503 still down", retry_after=0.0),
        ]
        settings_with_secret = SyncSettings(
            dropbox_db_path=str(tmp_path / "dlq.sqlite3"),
            dropbox_app_key="k",
            dropbox_app_secret="super-secret-value",
            dropbox_master_profile_path=isolated_path,
            expected_master_profile_path=isolated_path,
        )
        writer = MasterProfileWriter(
            client, profile_path=isolated_path, expected_profile_path=isolated_path
        )
        worker = SyncWorker(
            settings=settings_with_secret,
            store=store,
            client=client,
            master_profile_writer=writer,
            base_backoff_seconds=0.0,
            max_backoff_seconds=0.0,
            max_attempts=2,
        )
        store.enqueue_webhook_job("deliv-dl", ["dbid:1"], "sha-dl")
        await worker.run_once()

        row1 = store.list_master_profile_outbox_items()[0]
        assert row1.write_state == "pending"
        assert row1.attempts == 1
        assert row1.last_error is not None
        assert "super-secret-value" not in row1.last_error

        # Second attempt exhausts max_attempts=2 -> dead_letter -> watchdog detects degraded!
        await worker.dispatch_master_profile_once()
        row2 = store.list_master_profile_outbox_items()[0]
        assert row2.write_state == "dead_letter"
        assert row2.attempts == 2

        report = await run_watchdog(
            store,
            settings_with_secret,
            now=datetime.now(timezone.utc) + timedelta(seconds=1),
        )
        assert report["status"] == "degraded"
        assert "master_profile_outbox_dead_letter" in report["degraded_reasons"]
        assert report["master_profile_outbox"]["dead_letter"] == 1
    finally:
        store.close()


async def test_quarantined_tamper_never_writes_to_master_profile_outbox(tmp_path: Path) -> None:
    isolated_path = "/Documents/_isolated_tamper_guard.md"
    settings = SyncSettings(
        dropbox_db_path=str(tmp_path / "tamper.sqlite3"),
        dropbox_master_profile_path=isolated_path,
        expected_master_profile_path=isolated_path,
    )
    store = SyncStore(settings.db_path, folder_prefix=settings.dropbox_folder_prefix)
    try:
        hist_path = "/Documents/Progress Updates/2026-12-07-career-path-decision.md"
        hist_bytes = _progress_md("sec-1-1", "Original career file.")
        client = InMemoryDropboxRWClient(master_profile_path=isolated_path)
        await _init_isolated_baseline(
            client, store, settings, existing=((hist_path, hist_bytes, "id:hist", "rev-1"),)
        )

        # Simulate historical modification.
        client.folder_files[hist_path.lower()] = _progress_md("sec-1-1", "Tampered!")
        client.list_continue_responses.append(
            DropboxListFolderResult(
                entries=[make_entry(hist_path, file_id="id:hist", rev="rev-2")],
                cursor="cursor-tamper",
                has_more=False,
            )
        )
        writer = MasterProfileWriter(
            client, profile_path=isolated_path, expected_profile_path=isolated_path
        )
        worker = SyncWorker(
            settings=settings,
            store=store,
            client=client,
            master_profile_writer=writer,
        )
        store.enqueue_webhook_job("deliv-tamper", ["dbid:1"], "sha-tamper")
        await worker.run_once()

        assert store.list_master_profile_outbox_items() == []
        assert store.list_outbox_items() == []
        assert client.upload_attempts == 0
    finally:
        store.close()
