"""SQLite WAL state store with explicit migrations and atomic transactions."""

from __future__ import annotations

import json
import sqlite3
import threading
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Literal

from dropbox_sync.logging_utils import scrub_text
from dropbox_sync.models import (
    GitHubOutboxItem,
    IntegrityIncident,
    MasterProfileOutboxItem,
    ProcessingEvent,
    TrackedFile,
    WatchdogAlertState,
    WebhookJob,
)


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _ensure_utc(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _to_iso(dt: datetime) -> str:
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc).isoformat()


def _from_iso(raw: str) -> datetime:
    normalized = raw.replace("Z", "+00:00")
    parsed = datetime.fromisoformat(normalized)
    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


_MIGRATION_V1_SQL = """
CREATE TABLE IF NOT EXISTS sync_state (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    folder_prefix TEXT NOT NULL,
    cursor TEXT,
    baseline_initialized INTEGER NOT NULL DEFAULT 0,
    baseline_initialized_at TEXT,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS webhook_jobs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    delivery_key TEXT NOT NULL UNIQUE,
    account_ids_json TEXT NOT NULL,
    payload_sha256 TEXT NOT NULL,
    status TEXT NOT NULL CHECK (
        status IN ('pending', 'processing', 'completed', 'failed', 'dead_letter')
    ),
    attempts INTEGER NOT NULL DEFAULT 0,
    next_run_at TEXT NOT NULL,
    locked_at TEXT,
    last_error TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_webhook_jobs_status_next_run
    ON webhook_jobs(status, next_run_at, id);

CREATE INDEX IF NOT EXISTS idx_webhook_jobs_payload_status
    ON webhook_jobs(payload_sha256, status);

CREATE TABLE IF NOT EXISTS tracked_files (
    path_lower TEXT PRIMARY KEY,
    path_display TEXT NOT NULL,
    file_id TEXT,
    rev TEXT,
    content_hash TEXT,
    size INTEGER,
    status TEXT NOT NULL CHECK (status IN ('active', 'quarantined', 'deleted')),
    baseline_established_at TEXT NOT NULL,
    last_seen_at TEXT NOT NULL,
    rebaselined_at TEXT
);

CREATE INDEX IF NOT EXISTS idx_tracked_files_file_id
    ON tracked_files(file_id);

CREATE TABLE IF NOT EXISTS processing_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_key TEXT NOT NULL UNIQUE,
    job_id INTEGER REFERENCES webhook_jobs(id) ON DELETE SET NULL,
    event_type TEXT NOT NULL,
    path_lower TEXT NOT NULL,
    file_id TEXT,
    rev TEXT,
    content_hash TEXT,
    status TEXT NOT NULL,
    item_id TEXT,
    sanitized_payload_json TEXT,
    error_code TEXT,
    created_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_processing_events_path
    ON processing_events(path_lower, id);

CREATE TABLE IF NOT EXISTS integrity_incidents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    incident_type TEXT NOT NULL CHECK (
        incident_type IN (
            'historical_modified',
            'historical_deleted',
            'historical_renamed',
            'unexpected_baseline_mismatch'
        )
    ),
    severity TEXT NOT NULL CHECK (severity IN ('high', 'critical')),
    path_lower TEXT NOT NULL,
    related_path_lower TEXT,
    file_id TEXT,
    expected_rev TEXT,
    observed_rev TEXT,
    expected_content_hash TEXT,
    observed_content_hash TEXT,
    details TEXT NOT NULL,
    quarantined INTEGER NOT NULL DEFAULT 1,
    alert_payload_json TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_integrity_incidents_path
    ON integrity_incidents(path_lower, id);

CREATE TABLE IF NOT EXISTS rebaseline_audit (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    actor TEXT NOT NULL,
    reason TEXT NOT NULL,
    previous_cursor TEXT,
    new_cursor TEXT,
    files_rebaselined INTEGER NOT NULL,
    created_at TEXT NOT NULL
);
"""

_MIGRATION_V2_SQL = """
ALTER TABLE integrity_incidents ADD COLUMN incident_key TEXT;
CREATE UNIQUE INDEX IF NOT EXISTS idx_integrity_incidents_key
    ON integrity_incidents(incident_key)
    WHERE incident_key IS NOT NULL;
"""

_MIGRATION_V3_SQL = """
CREATE TABLE IF NOT EXISTS github_outbox (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_key TEXT NOT NULL UNIQUE,
    processing_event_id INTEGER REFERENCES processing_events(id) ON DELETE SET NULL,
    item_id TEXT NOT NULL,
    status TEXT NOT NULL,
    evidence_url TEXT,
    notes TEXT NOT NULL,
    confirm_completed INTEGER NOT NULL DEFAULT 0,
    dispatch_state TEXT NOT NULL CHECK (
        dispatch_state IN ('pending', 'dispatched', 'dead_letter')
    ),
    attempts INTEGER NOT NULL DEFAULT 0,
    next_attempt_at TEXT NOT NULL,
    last_error TEXT,
    dispatched_at TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_github_outbox_state_next
    ON github_outbox(dispatch_state, next_attempt_at, id);
"""

_MIGRATION_V4_SQL = """
CREATE TABLE IF NOT EXISTS watchdog_alert_state (
    alert_key TEXT PRIMARY KEY,
    status TEXT NOT NULL CHECK (status IN ('healthy', 'degraded')),
    fingerprint TEXT NOT NULL,
    last_alert_at TEXT,
    last_recovered_at TEXT,
    last_evaluated_at TEXT NOT NULL,
    consecutive_degraded_runs INTEGER NOT NULL DEFAULT 0,
    updated_at TEXT NOT NULL
);
"""

_MIGRATION_V5_SQL = """
CREATE TABLE IF NOT EXISTS master_profile_outbox (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_key TEXT NOT NULL UNIQUE,
    processing_event_id INTEGER REFERENCES processing_events(id) ON DELETE SET NULL,
    item_id TEXT NOT NULL,
    status TEXT NOT NULL,
    updated_at_iso TEXT NOT NULL,
    evidence_url TEXT,
    notes TEXT NOT NULL,
    confirm_completed INTEGER NOT NULL DEFAULT 0,
    source_path TEXT NOT NULL,
    file_id TEXT,
    rev TEXT,
    content_hash TEXT,
    recorded_at TEXT NOT NULL,
    write_state TEXT NOT NULL CHECK (
        write_state IN ('pending', 'appended', 'already_recorded', 'dead_letter')
    ),
    attempts INTEGER NOT NULL DEFAULT 0,
    next_attempt_at TEXT NOT NULL,
    last_error TEXT,
    written_rev TEXT,
    written_content_hash TEXT,
    written_at TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_master_profile_outbox_state_next
    ON master_profile_outbox(write_state, next_attempt_at, id);
"""

_MIGRATIONS: tuple[tuple[int, str, str], ...] = (
    (1, "initial_dropbox_sync_schema", _MIGRATION_V1_SQL),
    (2, "add_incident_key_idempotency", _MIGRATION_V2_SQL),
    (3, "add_github_outbox", _MIGRATION_V3_SQL),
    (4, "add_watchdog_alert_state", _MIGRATION_V4_SQL),
    (5, "add_master_profile_outbox", _MIGRATION_V5_SQL),
)


class SyncStore:
    """Thread-safe SQLite WAL persistence for dropbox-sync."""

    def __init__(
        self, db_path: Path | str, *, folder_prefix: str = "Documents/Progress Updates/"
    ) -> None:
        self._db_target = str(db_path)
        self._folder_prefix = folder_prefix
        self._lock = threading.RLock()

        if self._db_target != ":memory:":
            Path(self._db_target).parent.mkdir(parents=True, exist_ok=True)

        self._conn = sqlite3.connect(
            self._db_target,
            timeout=5.0,
            isolation_level=None,
            check_same_thread=False,
        )
        self._conn.row_factory = sqlite3.Row
        self._configure_pragmas()
        self._apply_migrations()

    def _configure_pragmas(self) -> None:
        with self._lock:
            self._conn.execute("PRAGMA journal_mode=WAL;")
            self._conn.execute("PRAGMA busy_timeout=5000;")
            self._conn.execute("PRAGMA foreign_keys=ON;")

    @contextmanager
    def _transaction(self) -> Iterator[sqlite3.Connection]:
        with self._lock:
            self._conn.execute("BEGIN IMMEDIATE;")
            try:
                yield self._conn
            except Exception:
                self._conn.execute("ROLLBACK;")
                raise
            else:
                self._conn.execute("COMMIT;")

    def _apply_migrations(self) -> None:
        with self._transaction() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS schema_migrations (
                    version INTEGER PRIMARY KEY,
                    name TEXT NOT NULL,
                    applied_at TEXT NOT NULL
                );
                """
            )
            applied_rows = conn.execute("SELECT version FROM schema_migrations;").fetchall()
            applied = {int(row["version"]) for row in applied_rows}
            now_iso = _to_iso(_utc_now())

            for version, name, ddl in _MIGRATIONS:
                if version in applied:
                    continue
                for statement in ddl.strip().split(";"):
                    stmt = statement.strip()
                    if stmt:
                        conn.execute(stmt + ";")
                conn.execute(
                    "INSERT INTO schema_migrations (version, name, applied_at) VALUES (?, ?, ?);",
                    (version, name, now_iso),
                )

            conn.execute(
                """
                INSERT OR IGNORE INTO sync_state (
                    id, folder_prefix, cursor, baseline_initialized,
                    baseline_initialized_at, updated_at
                ) VALUES (1, ?, NULL, 0, NULL, ?);
                """,
                (self._folder_prefix, now_iso),
            )

    def close(self) -> None:
        """Close the underlying SQLite connection."""
        with self._lock:
            self._conn.close()

    def ping(self) -> bool:
        """Verify SQLite connectivity."""
        with self._lock:
            row = self._conn.execute("SELECT 1;").fetchone()
            return row is not None and int(row[0]) == 1

    def get_applied_migrations(self) -> list[tuple[int, str, str]]:
        """Return applied migration records ordered by version."""
        with self._lock:
            rows = self._conn.execute(
                "SELECT version, name, applied_at FROM schema_migrations ORDER BY version ASC;"
            ).fetchall()
            return [(int(r["version"]), str(r["name"]), str(r["applied_at"])) for r in rows]

    def get_sync_state(self) -> dict[str, Any]:
        """Return the singleton sync_state row as a dictionary."""
        with self._lock:
            row = self._conn.execute(
                """
                SELECT folder_prefix, cursor, baseline_initialized,
                       baseline_initialized_at, updated_at
                FROM sync_state WHERE id = 1;
                """
            ).fetchone()
            if row is None:
                raise RuntimeError("sync_state row is missing.")
            return {
                "folder_prefix": str(row["folder_prefix"]),
                "cursor": row["cursor"],
                "baseline_initialized": bool(row["baseline_initialized"]),
                "baseline_initialized_at": row["baseline_initialized_at"],
                "updated_at": str(row["updated_at"]),
            }

    def get_cursor(self) -> str | None:
        """Return the currently stored Dropbox cursor or None."""
        state = self.get_sync_state()
        cursor = state["cursor"]
        return str(cursor) if cursor is not None else None

    def is_baseline_initialized(self) -> bool:
        """Return whether the initial append-only baseline has been established."""
        return bool(self.get_sync_state()["baseline_initialized"])

    def _row_to_job(self, row: sqlite3.Row) -> WebhookJob:
        return WebhookJob(
            id=int(row["id"]),
            delivery_key=str(row["delivery_key"]),
            account_ids=list(json.loads(row["account_ids_json"])),
            payload_sha256=str(row["payload_sha256"]),
            status=str(row["status"]),  # type: ignore[arg-type]
            attempts=int(row["attempts"]),
            next_run_at=_from_iso(str(row["next_run_at"])),
            locked_at=_from_iso(str(row["locked_at"])) if row["locked_at"] else None,
            last_error=str(row["last_error"]) if row["last_error"] is not None else None,
            created_at=_from_iso(str(row["created_at"])),
            updated_at=_from_iso(str(row["updated_at"])),
        )

    def _row_to_tracked_file(self, row: sqlite3.Row) -> TrackedFile:
        return TrackedFile(
            path_lower=str(row["path_lower"]),
            path_display=str(row["path_display"]),
            file_id=str(row["file_id"]) if row["file_id"] is not None else None,
            rev=str(row["rev"]) if row["rev"] is not None else None,
            content_hash=str(row["content_hash"]) if row["content_hash"] is not None else None,
            size=int(row["size"]) if row["size"] is not None else None,
            status=str(row["status"]),  # type: ignore[arg-type]
            baseline_established_at=_from_iso(str(row["baseline_established_at"])),
            last_seen_at=_from_iso(str(row["last_seen_at"])),
            rebaselined_at=(
                _from_iso(str(row["rebaselined_at"])) if row["rebaselined_at"] else None
            ),
        )

    def _row_to_processing_event(self, row: sqlite3.Row) -> ProcessingEvent:
        return ProcessingEvent(
            id=int(row["id"]),
            event_key=str(row["event_key"]),
            job_id=int(row["job_id"]) if row["job_id"] is not None else None,
            event_type=str(row["event_type"]),
            path_lower=str(row["path_lower"]),
            file_id=str(row["file_id"]) if row["file_id"] is not None else None,
            rev=str(row["rev"]) if row["rev"] is not None else None,
            content_hash=str(row["content_hash"]) if row["content_hash"] is not None else None,
            status=str(row["status"]),
            item_id=str(row["item_id"]) if row["item_id"] is not None else None,
            sanitized_payload_json=(
                str(row["sanitized_payload_json"])
                if row["sanitized_payload_json"] is not None
                else None
            ),
            error_code=str(row["error_code"]) if row["error_code"] is not None else None,
            created_at=_from_iso(str(row["created_at"])),
        )

    def _row_to_outbox_item(self, row: sqlite3.Row) -> GitHubOutboxItem:
        return GitHubOutboxItem(
            id=int(row["id"]),
            event_key=str(row["event_key"]),
            processing_event_id=(
                int(row["processing_event_id"]) if row["processing_event_id"] is not None else None
            ),
            item_id=str(row["item_id"]),
            status=str(row["status"]),
            evidence_url=(str(row["evidence_url"]) if row["evidence_url"] is not None else None),
            notes=str(row["notes"]),
            confirm_completed=bool(row["confirm_completed"]),
            dispatch_state=str(row["dispatch_state"]),  # type: ignore[arg-type]
            attempts=int(row["attempts"]),
            next_attempt_at=_from_iso(str(row["next_attempt_at"])),
            last_error=str(row["last_error"]) if row["last_error"] is not None else None,
            dispatched_at=(_from_iso(str(row["dispatched_at"])) if row["dispatched_at"] else None),
            created_at=_from_iso(str(row["created_at"])),
            updated_at=_from_iso(str(row["updated_at"])),
        )

    def _row_to_master_profile_outbox_item(self, row: sqlite3.Row) -> MasterProfileOutboxItem:
        return MasterProfileOutboxItem(
            id=int(row["id"]),
            event_key=str(row["event_key"]),
            processing_event_id=(
                int(row["processing_event_id"]) if row["processing_event_id"] is not None else None
            ),
            item_id=str(row["item_id"]),
            status=str(row["status"]),
            updated_at_iso=str(row["updated_at_iso"]),
            evidence_url=(str(row["evidence_url"]) if row["evidence_url"] is not None else None),
            notes=str(row["notes"]),
            confirm_completed=bool(row["confirm_completed"]),
            source_path=str(row["source_path"]),
            file_id=(str(row["file_id"]) if row["file_id"] is not None else None),
            rev=(str(row["rev"]) if row["rev"] is not None else None),
            content_hash=(str(row["content_hash"]) if row["content_hash"] is not None else None),
            recorded_at=_from_iso(str(row["recorded_at"])),
            write_state=str(row["write_state"]),  # type: ignore[arg-type]
            attempts=int(row["attempts"]),
            next_attempt_at=_from_iso(str(row["next_attempt_at"])),
            last_error=str(row["last_error"]) if row["last_error"] is not None else None,
            written_rev=(str(row["written_rev"]) if row["written_rev"] is not None else None),
            written_content_hash=(
                str(row["written_content_hash"])
                if row["written_content_hash"] is not None
                else None
            ),
            written_at=(_from_iso(str(row["written_at"])) if row["written_at"] else None),
            created_at=_from_iso(str(row["created_at"])),
            updated_at=_from_iso(str(row["updated_at"])),
        )

    def _row_to_incident(self, row: sqlite3.Row) -> IntegrityIncident:
        return IntegrityIncident(
            id=int(row["id"]),
            incident_key=str(row["incident_key"]) if row["incident_key"] is not None else "",
            incident_type=str(row["incident_type"]),  # type: ignore[arg-type]
            severity=str(row["severity"]),  # type: ignore[arg-type]
            path_lower=str(row["path_lower"]),
            related_path_lower=(
                str(row["related_path_lower"]) if row["related_path_lower"] is not None else None
            ),
            file_id=str(row["file_id"]) if row["file_id"] is not None else None,
            expected_rev=str(row["expected_rev"]) if row["expected_rev"] is not None else None,
            observed_rev=str(row["observed_rev"]) if row["observed_rev"] is not None else None,
            expected_content_hash=(
                str(row["expected_content_hash"])
                if row["expected_content_hash"] is not None
                else None
            ),
            observed_content_hash=(
                str(row["observed_content_hash"])
                if row["observed_content_hash"] is not None
                else None
            ),
            details=str(row["details"]),
            quarantined=bool(row["quarantined"]),
            alert_payload_json=str(row["alert_payload_json"]),
            created_at=_from_iso(str(row["created_at"])),
        )

    def find_active_job_by_payload_hash(self, payload_sha256: str) -> WebhookJob | None:
        """Return an active pending/processing job matching payload_sha256, if any."""
        with self._lock:
            row = self._conn.execute(
                """
                SELECT * FROM webhook_jobs
                WHERE payload_sha256 = ? AND status IN ('pending', 'processing')
                ORDER BY id ASC
                LIMIT 1;
                """,
                (payload_sha256,),
            ).fetchone()
            return self._row_to_job(row) if row is not None else None

    def enqueue_webhook_job(
        self,
        delivery_key: str,
        account_ids: Sequence[str],
        payload_sha256: str,
        *,
        now: datetime | None = None,
    ) -> tuple[WebhookJob, bool]:
        """Enqueue a webhook job idempotently by delivery_key.

        Returns (job, created) where created is False if delivery_key already existed.
        """
        ts_iso = _to_iso(now or _utc_now())
        accounts_json = json.dumps(list(account_ids), ensure_ascii=True)
        with self._transaction() as conn:
            existing = conn.execute(
                "SELECT * FROM webhook_jobs WHERE delivery_key = ?;",
                (delivery_key,),
            ).fetchone()
            if existing is not None:
                return self._row_to_job(existing), False

            cursor = conn.execute(
                """
                INSERT INTO webhook_jobs (
                    delivery_key, account_ids_json, payload_sha256, status,
                    attempts, next_run_at, locked_at, last_error, created_at, updated_at
                ) VALUES (?, ?, ?, 'pending', 0, ?, NULL, NULL, ?, ?);
                """,
                (delivery_key, accounts_json, payload_sha256, ts_iso, ts_iso, ts_iso),
            )
            row = conn.execute(
                "SELECT * FROM webhook_jobs WHERE id = ?;",
                (cursor.lastrowid,),
            ).fetchone()
            if row is None:
                raise RuntimeError("Failed to fetch inserted webhook job.")
            return self._row_to_job(row), True

    def claim_next_pending_job(self, *, now: datetime | None = None) -> WebhookJob | None:
        """Atomically claim the oldest ready pending job and mark it processing."""
        now_dt = now or _utc_now()
        now_iso = _to_iso(now_dt)
        with self._transaction() as conn:
            row = conn.execute(
                """
                SELECT * FROM webhook_jobs
                WHERE status = 'pending' AND next_run_at <= ?
                ORDER BY next_run_at ASC, id ASC
                LIMIT 1;
                """,
                (now_iso,),
            ).fetchone()
            if row is None:
                return None

            job_id = int(row["id"])
            updated = conn.execute(
                """
                UPDATE webhook_jobs
                SET status = 'processing', locked_at = ?, updated_at = ?
                WHERE id = ? AND status = 'pending';
                """,
                (now_iso, now_iso, job_id),
            )
            if updated.rowcount != 1:
                return None

            claimed = conn.execute(
                "SELECT * FROM webhook_jobs WHERE id = ?;",
                (job_id,),
            ).fetchone()
            return self._row_to_job(claimed) if claimed is not None else None

    def complete_job(self, job_id: int, *, now: datetime | None = None) -> None:
        """Mark a processing job as completed."""
        now_iso = _to_iso(now or _utc_now())
        with self._transaction() as conn:
            conn.execute(
                """
                UPDATE webhook_jobs
                SET status = 'completed', locked_at = NULL, updated_at = ?
                WHERE id = ?;
                """,
                (now_iso, job_id),
            )

    def fail_job(
        self,
        job_id: int,
        error: str,
        *,
        now: datetime | None = None,
    ) -> WebhookJob:
        """Mark a job as non-retriably failed with a sanitized reason."""
        now_iso = _to_iso(now or _utc_now())
        safe_error = scrub_text(error)[:500]
        with self._transaction() as conn:
            conn.execute(
                """
                UPDATE webhook_jobs
                SET status = 'failed', locked_at = NULL, last_error = ?, updated_at = ?
                WHERE id = ?;
                """,
                (safe_error, now_iso, job_id),
            )
            row = conn.execute(
                "SELECT * FROM webhook_jobs WHERE id = ?;",
                (job_id,),
            ).fetchone()
            if row is None:
                raise KeyError(f"WebhookJob {job_id} not found.")
            return self._row_to_job(row)

    def schedule_job_retry(
        self,
        job_id: int,
        error: str,
        delay_seconds: float,
        *,
        max_attempts: int = 5,
        now: datetime | None = None,
    ) -> WebhookJob:
        """Reschedule a failed job with backoff or dead-letter after max_attempts."""
        now_dt = now or _utc_now()
        now_iso = _to_iso(now_dt)
        next_run_iso = _to_iso(now_dt + timedelta(seconds=max(0.0, delay_seconds)))
        safe_error = scrub_text(error)[:500]

        with self._transaction() as conn:
            row = conn.execute(
                "SELECT * FROM webhook_jobs WHERE id = ?;",
                (job_id,),
            ).fetchone()
            if row is None:
                raise KeyError(f"WebhookJob {job_id} not found.")

            new_attempts = int(row["attempts"]) + 1
            new_status = "dead_letter" if new_attempts >= max_attempts else "pending"
            conn.execute(
                """
                UPDATE webhook_jobs
                SET status = ?, attempts = ?, next_run_at = ?,
                    locked_at = NULL, last_error = ?, updated_at = ?
                WHERE id = ?;
                """,
                (new_status, new_attempts, next_run_iso, safe_error, now_iso, job_id),
            )
            updated = conn.execute(
                "SELECT * FROM webhook_jobs WHERE id = ?;",
                (job_id,),
            ).fetchone()
            if updated is None:
                raise RuntimeError("Failed to reload updated webhook job.")
            return self._row_to_job(updated)

    def recover_stale_jobs(
        self,
        *,
        stale_after_seconds: float | None = None,
        now: datetime | None = None,
    ) -> int:
        """Reset interrupted 'processing' jobs back to 'pending' on worker startup."""
        now_dt = now or _utc_now()
        now_iso = _to_iso(now_dt)
        with self._transaction() as conn:
            if stale_after_seconds is None:
                cur = conn.execute(
                    """
                    UPDATE webhook_jobs
                    SET status = 'pending', locked_at = NULL, updated_at = ?
                    WHERE status = 'processing';
                    """,
                    (now_iso,),
                )
            else:
                cutoff_iso = _to_iso(now_dt - timedelta(seconds=max(0.0, stale_after_seconds)))
                cur = conn.execute(
                    """
                    UPDATE webhook_jobs
                    SET status = 'pending', locked_at = NULL, updated_at = ?
                    WHERE status = 'processing'
                      AND (locked_at IS NULL OR locked_at <= ?);
                    """,
                    (now_iso, cutoff_iso),
                )
            return int(cur.rowcount)

    def get_job(self, job_id: int) -> WebhookJob | None:
        """Fetch a webhook job by ID."""
        with self._lock:
            row = self._conn.execute(
                "SELECT * FROM webhook_jobs WHERE id = ?;",
                (job_id,),
            ).fetchone()
            return self._row_to_job(row) if row is not None else None

    def list_jobs(self, *, status: str | None = None) -> list[WebhookJob]:
        """List webhook jobs optionally filtered by status."""
        with self._lock:
            if status is None:
                rows = self._conn.execute("SELECT * FROM webhook_jobs ORDER BY id ASC;").fetchall()
            else:
                rows = self._conn.execute(
                    "SELECT * FROM webhook_jobs WHERE status = ? ORDER BY id ASC;",
                    (status,),
                ).fetchall()
            return [self._row_to_job(r) for r in rows]

    def count_pending_jobs(self) -> int:
        """Return the number of pending or processing webhook jobs."""
        with self._lock:
            row = self._conn.execute(
                """
                SELECT COUNT(*) AS cnt FROM webhook_jobs
                WHERE status IN ('pending', 'processing');
                """
            ).fetchone()
            return int(row["cnt"]) if row is not None else 0

    def get_tracked_file(self, path_lower: str) -> TrackedFile | None:
        """Fetch a tracked file baseline record by normalized path_lower."""
        with self._lock:
            row = self._conn.execute(
                "SELECT * FROM tracked_files WHERE path_lower = ?;",
                (path_lower,),
            ).fetchone()
            return self._row_to_tracked_file(row) if row is not None else None

    def get_tracked_by_file_id(self, file_id: str) -> TrackedFile | None:
        """Fetch a tracked file baseline record by Dropbox file_id."""
        with self._lock:
            row = self._conn.execute(
                "SELECT * FROM tracked_files WHERE file_id = ? LIMIT 1;",
                (file_id,),
            ).fetchone()
            return self._row_to_tracked_file(row) if row is not None else None

    def list_tracked_files(self, *, status: str | None = None) -> list[TrackedFile]:
        """List tracked baseline records ordered by path_lower."""
        with self._lock:
            if status is None:
                rows = self._conn.execute(
                    "SELECT * FROM tracked_files ORDER BY path_lower ASC;"
                ).fetchall()
            else:
                rows = self._conn.execute(
                    "SELECT * FROM tracked_files WHERE status = ? ORDER BY path_lower ASC;",
                    (status,),
                ).fetchall()
            return [self._row_to_tracked_file(r) for r in rows]

    def list_processing_events(self) -> list[ProcessingEvent]:
        """List processing events ordered chronologically."""
        with self._lock:
            rows = self._conn.execute("SELECT * FROM processing_events ORDER BY id ASC;").fetchall()
            return [self._row_to_processing_event(r) for r in rows]

    def list_incidents(self) -> list[IntegrityIncident]:
        """List integrity incidents ordered chronologically."""
        with self._lock:
            rows = self._conn.execute(
                "SELECT * FROM integrity_incidents ORDER BY id ASC;"
            ).fetchall()
            return [self._row_to_incident(r) for r in rows]

    def has_incident_key(self, incident_key: str) -> bool:
        """Return whether an incident with this deterministic key is already stored."""
        if not incident_key:
            return False
        with self._lock:
            row = self._conn.execute(
                "SELECT 1 FROM integrity_incidents WHERE incident_key = ? LIMIT 1;",
                (incident_key,),
            ).fetchone()
            return row is not None

    def list_rebaseline_audits(self) -> list[dict[str, Any]]:
        """List explicit manual rebaseline audit records."""
        with self._lock:
            rows = self._conn.execute("SELECT * FROM rebaseline_audit ORDER BY id ASC;").fetchall()
            return [
                {
                    "id": int(r["id"]),
                    "actor": str(r["actor"]),
                    "reason": str(r["reason"]),
                    "previous_cursor": r["previous_cursor"],
                    "new_cursor": r["new_cursor"],
                    "files_rebaselined": int(r["files_rebaselined"]),
                    "created_at": str(r["created_at"]),
                }
                for r in rows
            ]

    def initialize_baseline_atomically(
        self,
        *,
        folder_prefix: str,
        cursor: str,
        files: Sequence[TrackedFile],
        now: datetime | None = None,
    ) -> bool:
        """Establish the initial append-only baseline idempotently in one transaction.

        Returns True if baseline was initialized by this call, False if already initialized.
        """
        now_iso = _to_iso(now or _utc_now())
        with self._transaction() as conn:
            row = conn.execute(
                "SELECT baseline_initialized FROM sync_state WHERE id = 1;"
            ).fetchone()
            if row is not None and int(row["baseline_initialized"]) == 1:
                return False

            for item in files:
                conn.execute(
                    """
                    INSERT OR IGNORE INTO tracked_files (
                        path_lower, path_display, file_id, rev, content_hash, size,
                        status, baseline_established_at, last_seen_at, rebaselined_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
                    """,
                    (
                        item.path_lower,
                        item.path_display,
                        item.file_id,
                        item.rev,
                        item.content_hash,
                        item.size,
                        item.status,
                        _to_iso(item.baseline_established_at),
                        _to_iso(item.last_seen_at),
                        _to_iso(item.rebaselined_at) if item.rebaselined_at else None,
                    ),
                )

            conn.execute(
                """
                UPDATE sync_state
                SET folder_prefix = ?,
                    cursor = ?,
                    baseline_initialized = 1,
                    baseline_initialized_at = ?,
                    updated_at = ?
                WHERE id = 1;
                """,
                (folder_prefix, cursor, now_iso, now_iso),
            )
            return True

    def commit_sync_batch(
        self,
        *,
        new_cursor: str | None = None,
        tracked_inserts: Sequence[TrackedFile] = (),
        tracked_updates: Sequence[TrackedFile] = (),
        processing_events: Sequence[ProcessingEvent] = (),
        incidents: Sequence[IntegrityIncident] = (),
        job_id: int | None = None,
        complete_job: bool = False,
        now: datetime | None = None,
    ) -> None:
        """Atomically commit tracked file changes, events, incidents, cursor, and job completion."""
        now_iso = _to_iso(now or _utc_now())
        with self._transaction() as conn:
            for item in tracked_inserts:
                conn.execute(
                    """
                    INSERT INTO tracked_files (
                        path_lower, path_display, file_id, rev, content_hash, size,
                        status, baseline_established_at, last_seen_at, rebaselined_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(path_lower) DO UPDATE SET
                        path_display = excluded.path_display,
                        file_id = excluded.file_id,
                        rev = excluded.rev,
                        content_hash = excluded.content_hash,
                        size = excluded.size,
                        status = excluded.status,
                        last_seen_at = excluded.last_seen_at;
                    """,
                    (
                        item.path_lower,
                        item.path_display,
                        item.file_id,
                        item.rev,
                        item.content_hash,
                        item.size,
                        item.status,
                        _to_iso(item.baseline_established_at),
                        _to_iso(item.last_seen_at),
                        _to_iso(item.rebaselined_at) if item.rebaselined_at else None,
                    ),
                )

            for item in tracked_updates:
                conn.execute(
                    """
                    UPDATE tracked_files
                    SET path_display = ?,
                        file_id = ?,
                        rev = ?,
                        content_hash = ?,
                        size = ?,
                        status = ?,
                        last_seen_at = ?,
                        rebaselined_at = ?
                    WHERE path_lower = ?;
                    """,
                    (
                        item.path_display,
                        item.file_id,
                        item.rev,
                        item.content_hash,
                        item.size,
                        item.status,
                        _to_iso(item.last_seen_at),
                        _to_iso(item.rebaselined_at) if item.rebaselined_at else None,
                        item.path_lower,
                    ),
                )

            for ev in processing_events:
                cur = conn.execute(
                    """
                    INSERT OR IGNORE INTO processing_events (
                        event_key, job_id, event_type, path_lower, file_id, rev, content_hash,
                        status, item_id, sanitized_payload_json, error_code, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
                    """,
                    (
                        ev.event_key,
                        ev.job_id if ev.job_id is not None else job_id,
                        ev.event_type,
                        ev.path_lower,
                        ev.file_id,
                        ev.rev,
                        ev.content_hash,
                        ev.status,
                        ev.item_id,
                        ev.sanitized_payload_json,
                        ev.error_code,
                        _to_iso(ev.created_at),
                    ),
                )
                if (
                    cur.rowcount > 0
                    and ev.event_type == "progress_update"
                    and ev.status == "processed"
                    and ev.sanitized_payload_json
                ):
                    payload = json.loads(ev.sanitized_payload_json)
                    if (
                        isinstance(payload, dict)
                        and "item_id" in payload
                        and "status" in payload
                        and "summary" in payload
                    ):
                        conn.execute(
                            """
                            INSERT OR IGNORE INTO github_outbox (
                                event_key, processing_event_id, item_id, status,
                                evidence_url, notes, confirm_completed,
                                dispatch_state, attempts, next_attempt_at,
                                created_at, updated_at
                            ) VALUES (?, ?, ?, ?, ?, ?, ?, 'pending', 0, ?, ?, ?);
                            """,
                            (
                                ev.event_key,
                                cur.lastrowid,
                                str(payload["item_id"]),
                                str(payload["status"]),
                                payload.get("evidence_url"),
                                str(payload["summary"]),
                                1 if bool(payload.get("confirm_completed", False)) else 0,
                                now_iso,
                                now_iso,
                                now_iso,
                            ),
                        )
                        if "updated_at" in payload and "source_path" in payload:
                            recorded_iso = str(payload.get("recorded_at") or _to_iso(ev.created_at))
                            conn.execute(
                                """
                                INSERT OR IGNORE INTO master_profile_outbox (
                                    event_key, processing_event_id, item_id, status,
                                    updated_at_iso, evidence_url, notes, confirm_completed,
                                    source_path, file_id, rev, content_hash, recorded_at,
                                    write_state, attempts, next_attempt_at,
                                    created_at, updated_at
                                ) VALUES (
                                    ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,
                                    'pending', 0, ?, ?, ?
                                );
                                """,
                                (
                                    ev.event_key,
                                    cur.lastrowid,
                                    str(payload["item_id"]),
                                    str(payload["status"]),
                                    str(payload["updated_at"]),
                                    payload.get("evidence_url"),
                                    str(payload["summary"]),
                                    1 if bool(payload.get("confirm_completed", False)) else 0,
                                    str(payload["source_path"]),
                                    payload.get("file_id", ev.file_id),
                                    payload.get("rev", ev.rev),
                                    payload.get("content_hash", ev.content_hash),
                                    recorded_iso,
                                    now_iso,
                                    now_iso,
                                    now_iso,
                                ),
                            )

            for inc in incidents:
                conn.execute(
                    """
                    INSERT OR IGNORE INTO integrity_incidents (
                        incident_key, incident_type, severity, path_lower, related_path_lower,
                        file_id, expected_rev, observed_rev, expected_content_hash,
                        observed_content_hash, details, quarantined,
                        alert_payload_json, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
                    """,
                    (
                        inc.incident_key,
                        inc.incident_type,
                        inc.severity,
                        inc.path_lower,
                        inc.related_path_lower,
                        inc.file_id,
                        inc.expected_rev,
                        inc.observed_rev,
                        inc.expected_content_hash,
                        inc.observed_content_hash,
                        inc.details,
                        1 if inc.quarantined else 0,
                        inc.alert_payload_json,
                        _to_iso(inc.created_at),
                    ),
                )

            if new_cursor is not None:
                conn.execute(
                    "UPDATE sync_state SET cursor = ?, updated_at = ? WHERE id = 1;",
                    (new_cursor, now_iso),
                )

            if complete_job and job_id is not None:
                conn.execute(
                    """
                    UPDATE webhook_jobs
                    SET status = 'completed', locked_at = NULL, updated_at = ?
                    WHERE id = ?;
                    """,
                    (now_iso, job_id),
                )

    def apply_rebaseline_atomically(
        self,
        *,
        folder_prefix: str,
        new_cursor: str,
        files: Sequence[TrackedFile],
        actor: str,
        reason: str,
        now: datetime | None = None,
    ) -> int:
        """Explicitly replace baseline state after authorization and write rebaseline_audit."""
        now_iso = _to_iso(now or _utc_now())
        with self._transaction() as conn:
            state_row = conn.execute("SELECT cursor FROM sync_state WHERE id = 1;").fetchone()
            previous_cursor = (
                str(state_row["cursor"]) if state_row and state_row["cursor"] else None
            )

            conn.execute("DELETE FROM tracked_files;")
            for item in files:
                conn.execute(
                    """
                    INSERT INTO tracked_files (
                        path_lower, path_display, file_id, rev, content_hash, size,
                        status, baseline_established_at, last_seen_at, rebaselined_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
                    """,
                    (
                        item.path_lower,
                        item.path_display,
                        item.file_id,
                        item.rev,
                        item.content_hash,
                        item.size,
                        item.status,
                        _to_iso(item.baseline_established_at),
                        _to_iso(item.last_seen_at),
                        now_iso,
                    ),
                )

            conn.execute(
                """
                UPDATE sync_state
                SET folder_prefix = ?,
                    cursor = ?,
                    baseline_initialized = 1,
                    baseline_initialized_at = COALESCE(baseline_initialized_at, ?),
                    updated_at = ?
                WHERE id = 1;
                """,
                (folder_prefix, new_cursor, now_iso, now_iso),
            )

            conn.execute(
                """
                INSERT INTO rebaseline_audit (
                    actor, reason, previous_cursor, new_cursor, files_rebaselined, created_at
                ) VALUES (?, ?, ?, ?, ?, ?);
                """,
                (actor, reason, previous_cursor, new_cursor, len(files), now_iso),
            )
            return len(files)

    def list_outbox_items(self, *, dispatch_state: str | None = None) -> list[GitHubOutboxItem]:
        """List outbox rows ordered chronologically, optionally filtered by state."""
        with self._lock:
            if dispatch_state is None:
                rows = self._conn.execute("SELECT * FROM github_outbox ORDER BY id ASC;").fetchall()
            else:
                rows = self._conn.execute(
                    "SELECT * FROM github_outbox WHERE dispatch_state = ? ORDER BY id ASC;",
                    (dispatch_state,),
                ).fetchall()
            return [self._row_to_outbox_item(r) for r in rows]

    def list_due_outbox_items(
        self,
        *,
        limit: int = 20,
        now: datetime | None = None,
    ) -> list[GitHubOutboxItem]:
        """Return pending outbox items ready to be dispatched."""
        now_iso = _to_iso(now or _utc_now())
        with self._lock:
            rows = self._conn.execute(
                """
                SELECT * FROM github_outbox
                WHERE dispatch_state = 'pending' AND next_attempt_at <= ?
                ORDER BY id ASC
                LIMIT ?;
                """,
                (now_iso, limit),
            ).fetchall()
            return [self._row_to_outbox_item(r) for r in rows]

    def count_pending_outbox(self) -> int:
        """Return the number of pending GitHub outbox rows."""
        with self._lock:
            row = self._conn.execute(
                "SELECT COUNT(*) AS cnt FROM github_outbox WHERE dispatch_state = 'pending';"
            ).fetchone()
            return int(row["cnt"]) if row is not None else 0

    def mark_outbox_dispatched(
        self,
        outbox_id: int,
        *,
        now: datetime | None = None,
    ) -> GitHubOutboxItem:
        """Mark an outbox row as dispatched after GitHub accepts workflow_dispatch."""
        now_iso = _to_iso(now or _utc_now())
        with self._transaction() as conn:
            conn.execute(
                """
                UPDATE github_outbox
                SET dispatch_state = 'dispatched',
                    last_error = NULL,
                    dispatched_at = ?,
                    updated_at = ?
                WHERE id = ?;
                """,
                (now_iso, now_iso, outbox_id),
            )
            row = conn.execute(
                "SELECT * FROM github_outbox WHERE id = ?;",
                (outbox_id,),
            ).fetchone()
            if row is None:
                raise KeyError(f"GitHubOutboxItem {outbox_id} not found.")
            return self._row_to_outbox_item(row)

    def schedule_outbox_retry(
        self,
        outbox_id: int,
        error: str,
        delay_seconds: float,
        *,
        max_attempts: int = 5,
        dead_letter_immediately: bool = False,
        now: datetime | None = None,
    ) -> GitHubOutboxItem:
        """Reschedule or dead-letter an outbox item after dispatch failure."""
        now_dt = now or _utc_now()
        now_iso = _to_iso(now_dt)
        next_iso = _to_iso(now_dt + timedelta(seconds=max(0.0, delay_seconds)))
        safe_error = scrub_text(error)[:500]
        with self._transaction() as conn:
            row = conn.execute(
                "SELECT * FROM github_outbox WHERE id = ?;",
                (outbox_id,),
            ).fetchone()
            if row is None:
                raise KeyError(f"GitHubOutboxItem {outbox_id} not found.")

            new_attempts = int(row["attempts"]) + 1
            new_state = (
                "dead_letter"
                if (dead_letter_immediately or new_attempts >= max_attempts)
                else "pending"
            )
            conn.execute(
                """
                UPDATE github_outbox
                SET dispatch_state = ?,
                    attempts = ?,
                    next_attempt_at = ?,
                    last_error = ?,
                    updated_at = ?
                WHERE id = ?;
                """,
                (new_state, new_attempts, next_iso, safe_error, now_iso, outbox_id),
            )
            updated = conn.execute(
                "SELECT * FROM github_outbox WHERE id = ?;",
                (outbox_id,),
            ).fetchone()
            if updated is None:
                raise RuntimeError("Failed to reload updated outbox item.")
            return self._row_to_outbox_item(updated)

    def list_master_profile_outbox_items(
        self,
        *,
        write_state: str | None = None,
    ) -> list[MasterProfileOutboxItem]:
        """List Master Profile outbox rows chronologically, optionally filtered by state."""
        with self._lock:
            if write_state is None:
                rows = self._conn.execute(
                    "SELECT * FROM master_profile_outbox ORDER BY id ASC;"
                ).fetchall()
            else:
                rows = self._conn.execute(
                    "SELECT * FROM master_profile_outbox WHERE write_state = ? ORDER BY id ASC;",
                    (write_state,),
                ).fetchall()
            return [self._row_to_master_profile_outbox_item(r) for r in rows]

    def list_due_master_profile_outbox_items(
        self,
        *,
        limit: int = 20,
        now: datetime | None = None,
    ) -> list[MasterProfileOutboxItem]:
        """Return pending Master Profile outbox rows ready to be processed."""
        now_iso = _to_iso(now or _utc_now())
        with self._lock:
            rows = self._conn.execute(
                """
                SELECT * FROM master_profile_outbox
                WHERE write_state = 'pending' AND next_attempt_at <= ?
                ORDER BY id ASC
                LIMIT ?;
                """,
                (now_iso, limit),
            ).fetchall()
            return [self._row_to_master_profile_outbox_item(r) for r in rows]

    def count_pending_master_profile_outbox(self) -> int:
        """Return the number of pending Master Profile outbox rows."""
        with self._lock:
            row = self._conn.execute(
                "SELECT COUNT(*) AS cnt FROM master_profile_outbox WHERE write_state = 'pending';"
            ).fetchone()
            return int(row["cnt"]) if row is not None else 0

    def mark_master_profile_outbox_written(
        self,
        outbox_id: int,
        *,
        write_state: Literal["appended", "already_recorded"],
        written_rev: str | None,
        written_content_hash: str | None,
        now: datetime | None = None,
    ) -> MasterProfileOutboxItem:
        """Mark a Master Profile outbox row appended or already_recorded after verification."""
        now_iso = _to_iso(now or _utc_now())
        with self._transaction() as conn:
            conn.execute(
                """
                UPDATE master_profile_outbox
                SET write_state = ?,
                    last_error = NULL,
                    written_rev = ?,
                    written_content_hash = ?,
                    written_at = ?,
                    updated_at = ?
                WHERE id = ?;
                """,
                (write_state, written_rev, written_content_hash, now_iso, now_iso, outbox_id),
            )
            row = conn.execute(
                "SELECT * FROM master_profile_outbox WHERE id = ?;",
                (outbox_id,),
            ).fetchone()
            if row is None:
                raise KeyError(f"MasterProfileOutboxItem {outbox_id} not found.")
            return self._row_to_master_profile_outbox_item(row)

    def schedule_master_profile_outbox_retry(
        self,
        outbox_id: int,
        error: str,
        delay_seconds: float,
        *,
        max_attempts: int = 5,
        dead_letter_immediately: bool = False,
        now: datetime | None = None,
    ) -> MasterProfileOutboxItem:
        """Reschedule or dead-letter a Master Profile outbox row after failure."""
        now_dt = now or _utc_now()
        now_iso = _to_iso(now_dt)
        next_iso = _to_iso(now_dt + timedelta(seconds=max(0.0, delay_seconds)))
        safe_error = scrub_text(error)[:500]
        with self._transaction() as conn:
            row = conn.execute(
                "SELECT * FROM master_profile_outbox WHERE id = ?;",
                (outbox_id,),
            ).fetchone()
            if row is None:
                raise KeyError(f"MasterProfileOutboxItem {outbox_id} not found.")

            new_attempts = int(row["attempts"]) + 1
            new_state = (
                "dead_letter"
                if (dead_letter_immediately or new_attempts >= max_attempts)
                else "pending"
            )
            conn.execute(
                """
                UPDATE master_profile_outbox
                SET write_state = ?,
                    attempts = ?,
                    next_attempt_at = ?,
                    last_error = ?,
                    updated_at = ?
                WHERE id = ?;
                """,
                (new_state, new_attempts, next_iso, safe_error, now_iso, outbox_id),
            )
            updated = conn.execute(
                "SELECT * FROM master_profile_outbox WHERE id = ?;",
                (outbox_id,),
            ).fetchone()
            if updated is None:
                raise RuntimeError("Failed to reload updated Master Profile outbox item.")
            return self._row_to_master_profile_outbox_item(updated)

    def _row_to_watchdog_alert_state(self, row: sqlite3.Row) -> WatchdogAlertState:
        return WatchdogAlertState(
            alert_key=str(row["alert_key"]),
            status=str(row["status"]),  # type: ignore[arg-type]
            fingerprint=str(row["fingerprint"]),
            last_alert_at=(_from_iso(str(row["last_alert_at"])) if row["last_alert_at"] else None),
            last_recovered_at=(
                _from_iso(str(row["last_recovered_at"])) if row["last_recovered_at"] else None
            ),
            last_evaluated_at=_from_iso(str(row["last_evaluated_at"])),
            consecutive_degraded_runs=int(row["consecutive_degraded_runs"]),
            updated_at=_from_iso(str(row["updated_at"])),
        )

    def _collect_stuck_rows(
        self,
        *,
        table_name: Literal["github_outbox", "master_profile_outbox"],
        state_col: Literal["dispatch_state", "write_state"],
        stuck_seconds: float,
        now_dt: datetime,
    ) -> tuple[list[int], float | None]:
        rows = self._conn.execute(
            f"SELECT id, created_at FROM {table_name} "
            f"WHERE {state_col} = 'pending' ORDER BY id ASC;"
        ).fetchall()
        if not rows:
            return [], None

        ages: list[float] = []
        stuck_ids: list[int] = []
        for row in rows:
            age = max(0.0, (now_dt - _from_iso(str(row["created_at"]))).total_seconds())
            ages.append(age)
            if age >= stuck_seconds:
                stuck_ids.append(int(row["id"]))
        return stuck_ids, round(max(ages), 3)

    def _collect_stuck_outbox_ids(
        self,
        *,
        outbox_stuck_seconds: float,
        now_dt: datetime,
    ) -> tuple[list[int], float | None]:
        return self._collect_stuck_rows(
            table_name="github_outbox",
            state_col="dispatch_state",
            stuck_seconds=outbox_stuck_seconds,
            now_dt=now_dt,
        )

    def _collect_stuck_master_profile_outbox_ids(
        self,
        *,
        outbox_stuck_seconds: float,
        now_dt: datetime,
    ) -> tuple[list[int], float | None]:
        return self._collect_stuck_rows(
            table_name="master_profile_outbox",
            state_col="write_state",
            stuck_seconds=outbox_stuck_seconds,
            now_dt=now_dt,
        )

    def _collect_unacknowledged_incident_rows(self) -> list[sqlite3.Row]:
        rebaseline_row = self._conn.execute(
            "SELECT MAX(created_at) AS latest_rebaseline FROM rebaseline_audit;"
        ).fetchone()
        latest_rebaseline_raw = (
            str(rebaseline_row["latest_rebaseline"])
            if rebaseline_row is not None and rebaseline_row["latest_rebaseline"] is not None
            else None
        )
        rows = self._conn.execute(
            "SELECT id, incident_type, severity, created_at "
            "FROM integrity_incidents ORDER BY id ASC;"
        ).fetchall()
        if latest_rebaseline_raw is None:
            return rows
        cutoff_dt = _from_iso(latest_rebaseline_raw)
        return [row for row in rows if _from_iso(str(row["created_at"])) > cutoff_dt]

    def get_health_summary(
        self,
        *,
        outbox_stuck_seconds: float = 300.0,
        incident_recent_seconds: float = 86400.0,
        master_profile_enabled: bool = False,
        now: datetime | None = None,
    ) -> dict[str, Any]:
        """Return a sanitized read-only health summary across jobs, outboxes, and incidents."""
        now_dt = _ensure_utc(now or _utc_now())
        with self._lock:
            job_counts: dict[str, int] = {
                "pending": 0,
                "processing": 0,
                "completed": 0,
                "failed": 0,
                "dead_letter": 0,
            }
            for row in self._conn.execute(
                "SELECT status, COUNT(*) AS cnt FROM webhook_jobs GROUP BY status;"
            ).fetchall():
                status_key = str(row["status"])
                if status_key in job_counts:
                    job_counts[status_key] = int(row["cnt"])

            outbox_counts: dict[str, int] = {
                "pending": 0,
                "dispatched": 0,
                "dead_letter": 0,
            }
            for row in self._conn.execute(
                "SELECT dispatch_state, COUNT(*) AS cnt FROM github_outbox GROUP BY dispatch_state;"
            ).fetchall():
                state_key = str(row["dispatch_state"])
                if state_key in outbox_counts:
                    outbox_counts[state_key] = int(row["cnt"])

            stuck_ids, oldest_pending_age = self._collect_stuck_outbox_ids(
                outbox_stuck_seconds=outbox_stuck_seconds,
                now_dt=now_dt,
            )

            mp_counts: dict[str, int] = {
                "pending": 0,
                "appended": 0,
                "already_recorded": 0,
                "dead_letter": 0,
            }
            for row in self._conn.execute(
                "SELECT write_state, COUNT(*) AS cnt FROM master_profile_outbox "
                "GROUP BY write_state;"
            ).fetchall():
                mp_key = str(row["write_state"])
                if mp_key in mp_counts:
                    mp_counts[mp_key] = int(row["cnt"])

            mp_stuck_ids, mp_oldest_pending_age = self._collect_stuck_master_profile_outbox_ids(
                outbox_stuck_seconds=outbox_stuck_seconds,
                now_dt=now_dt,
            )

            all_incidents = self._conn.execute(
                "SELECT id, incident_type, severity, created_at "
                "FROM integrity_incidents ORDER BY id ASC;"
            ).fetchall()
            unack_rows = self._collect_unacknowledged_incident_rows()
            recent_cutoff = now_dt - timedelta(seconds=max(0.0, incident_recent_seconds))
            recent_count = sum(
                1 for row in all_incidents if _from_iso(str(row["created_at"])) >= recent_cutoff
            )

            latest_row = all_incidents[-1] if all_incidents else None
            latest_at = str(latest_row["created_at"]) if latest_row is not None else None
            latest_kind = str(latest_row["incident_type"]) if latest_row is not None else None
            latest_severity = str(latest_row["severity"]) if latest_row is not None else None

            degraded_reasons: list[str] = []
            if job_counts["failed"] > 0:
                degraded_reasons.append("webhook_jobs_failed")
            if job_counts["dead_letter"] > 0:
                degraded_reasons.append("webhook_jobs_dead_letter")
            if outbox_counts["dead_letter"] > 0:
                degraded_reasons.append("github_outbox_dead_letter")
            if len(stuck_ids) > 0:
                degraded_reasons.append("github_outbox_stuck_pending")
            if mp_counts["dead_letter"] > 0:
                degraded_reasons.append("master_profile_outbox_dead_letter")
            if master_profile_enabled and len(mp_stuck_ids) > 0:
                degraded_reasons.append("master_profile_outbox_stuck_pending")
            if len(unack_rows) > 0:
                degraded_reasons.append("integrity_incidents_unacknowledged")

            return {
                "degraded": bool(degraded_reasons),
                "degraded_reasons": degraded_reasons,
                "webhook_jobs": job_counts,
                "github_outbox": {
                    "pending": outbox_counts["pending"],
                    "dispatched": outbox_counts["dispatched"],
                    "dead_letter": outbox_counts["dead_letter"],
                    "oldest_pending_age_seconds": oldest_pending_age,
                    "stuck_pending": len(stuck_ids),
                    "stuck_threshold_seconds": outbox_stuck_seconds,
                },
                "master_profile_outbox": {
                    "enabled": master_profile_enabled,
                    "pending": mp_counts["pending"],
                    "appended": mp_counts["appended"],
                    "already_recorded": mp_counts["already_recorded"],
                    "dead_letter": mp_counts["dead_letter"],
                    "oldest_pending_age_seconds": mp_oldest_pending_age,
                    "stuck_pending": len(mp_stuck_ids) if master_profile_enabled else 0,
                    "stuck_threshold_seconds": outbox_stuck_seconds,
                },
                "integrity_incidents": {
                    "total": len(all_incidents),
                    "unacknowledged": len(unack_rows),
                    "recent": recent_count,
                    "recent_window_seconds": incident_recent_seconds,
                    "latest_at": latest_at,
                    "latest_kind": latest_kind,
                    "latest_severity": latest_severity,
                },
            }

    def get_degraded_item_ids(
        self,
        *,
        outbox_stuck_seconds: float = 300.0,
        master_profile_enabled: bool = False,
        now: datetime | None = None,
    ) -> dict[str, list[int]]:
        """Return sorted non-sensitive IDs of degraded jobs, outbox rows, and incidents."""
        now_dt = _ensure_utc(now or _utc_now())
        with self._lock:
            failed_job_ids = [
                int(r["id"])
                for r in self._conn.execute(
                    "SELECT id FROM webhook_jobs WHERE status = 'failed' ORDER BY id ASC;"
                ).fetchall()
            ]
            dead_job_ids = [
                int(r["id"])
                for r in self._conn.execute(
                    "SELECT id FROM webhook_jobs WHERE status = 'dead_letter' ORDER BY id ASC;"
                ).fetchall()
            ]
            dead_outbox_ids = [
                int(r["id"])
                for r in self._conn.execute(
                    "SELECT id FROM github_outbox WHERE dispatch_state = 'dead_letter' "
                    "ORDER BY id ASC;"
                ).fetchall()
            ]
            stuck_outbox_ids, _ = self._collect_stuck_outbox_ids(
                outbox_stuck_seconds=outbox_stuck_seconds,
                now_dt=now_dt,
            )
            dead_mp_ids = [
                int(r["id"])
                for r in self._conn.execute(
                    "SELECT id FROM master_profile_outbox WHERE write_state = 'dead_letter' "
                    "ORDER BY id ASC;"
                ).fetchall()
            ]
            if master_profile_enabled:
                stuck_mp_ids, _ = self._collect_stuck_master_profile_outbox_ids(
                    outbox_stuck_seconds=outbox_stuck_seconds,
                    now_dt=now_dt,
                )
            else:
                stuck_mp_ids = []
            unack_incident_ids = [
                int(r["id"]) for r in self._collect_unacknowledged_incident_rows()
            ]
            return {
                "webhook_failed_ids": failed_job_ids,
                "webhook_dead_letter_ids": dead_job_ids,
                "outbox_dead_letter_ids": dead_outbox_ids,
                "outbox_stuck_ids": stuck_outbox_ids,
                "master_profile_dead_letter_ids": dead_mp_ids,
                "master_profile_stuck_ids": stuck_mp_ids,
                "unacknowledged_incident_ids": unack_incident_ids,
            }

    def get_watchdog_alert_state(
        self,
        alert_key: str = "dropbox_sync_watchdog",
    ) -> WatchdogAlertState | None:
        """Fetch persisted watchdog alert deduplication state, if present."""
        with self._lock:
            row = self._conn.execute(
                "SELECT * FROM watchdog_alert_state WHERE alert_key = ?;",
                (alert_key,),
            ).fetchone()
            return self._row_to_watchdog_alert_state(row) if row is not None else None

    def upsert_watchdog_alert_state(self, state: WatchdogAlertState) -> WatchdogAlertState:
        """Insert or update persisted watchdog alert deduplication state atomically."""
        with self._transaction() as conn:
            conn.execute(
                """
                INSERT INTO watchdog_alert_state (
                    alert_key, status, fingerprint, last_alert_at, last_recovered_at,
                    last_evaluated_at, consecutive_degraded_runs, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(alert_key) DO UPDATE SET
                    status = excluded.status,
                    fingerprint = excluded.fingerprint,
                    last_alert_at = excluded.last_alert_at,
                    last_recovered_at = excluded.last_recovered_at,
                    last_evaluated_at = excluded.last_evaluated_at,
                    consecutive_degraded_runs = excluded.consecutive_degraded_runs,
                    updated_at = excluded.updated_at;
                """,
                (
                    state.alert_key,
                    state.status,
                    state.fingerprint,
                    _to_iso(state.last_alert_at) if state.last_alert_at else None,
                    _to_iso(state.last_recovered_at) if state.last_recovered_at else None,
                    _to_iso(state.last_evaluated_at),
                    state.consecutive_degraded_runs,
                    _to_iso(state.updated_at),
                ),
            )
            row = conn.execute(
                "SELECT * FROM watchdog_alert_state WHERE alert_key = ?;",
                (state.alert_key,),
            ).fetchone()
            if row is None:
                raise RuntimeError("Failed to reload watchdog_alert_state row.")
            return self._row_to_watchdog_alert_state(row)
