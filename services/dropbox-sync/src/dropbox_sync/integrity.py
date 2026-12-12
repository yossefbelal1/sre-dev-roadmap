"""Append-only baseline initialization, tamper detection, quarantine, and rebaseline."""

from __future__ import annotations

import hmac
import json
import logging
from collections.abc import Sequence
from dataclasses import dataclass, field
from datetime import datetime, timezone

from dropbox_sync.config import DEFAULT_FOLDER_PREFIX, normalize_folder_prefix
from dropbox_sync.db import SyncStore
from dropbox_sync.dropbox_client import DropboxClient, DropboxNotFoundError
from dropbox_sync.models import (
    DropboxEntry,
    IncidentType,
    IntegrityIncident,
    ProcessingEvent,
    SanitizedProgressEvent,
    TrackedFile,
)
from dropbox_sync.validator import (
    MarkdownValidationError,
    build_sanitized_progress_event,
    validate_progress_markdown,
)

logger = logging.getLogger("dropbox_sync.integrity")


class UnauthorizedRebaselineError(PermissionError):
    """Raised when manual rebaseline authorization fails."""


class BaselineNotInitializedError(RuntimeError):
    """Raised when sync entry processing is attempted before baseline initialization."""


@dataclass(frozen=True)
class BaselineInitResult:
    """Outcome of idempotent baseline initialization."""

    initialized: bool
    already_initialized: bool
    files_recorded: int
    cursor: str


@dataclass(frozen=True)
class RebaselineResult:
    """Outcome of an authorized manual rebaseline."""

    actor: str
    reason: str
    files_rebaselined: int
    cursor: str


@dataclass(frozen=True)
class ProcessEntriesResult:
    """Outcome of processing a batch of Dropbox delta/listing entries."""

    accepted_events: list[SanitizedProgressEvent] = field(default_factory=list)
    incidents: list[IntegrityIncident] = field(default_factory=list)
    rejected_paths: list[str] = field(default_factory=list)
    unchanged_count: int = 0


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _api_folder_path(folder_prefix: str) -> str:
    trimmed = normalize_folder_prefix(folder_prefix).strip("/")
    return f"/{trimmed}" if trimmed else ""


def _is_under_prefix(path_lower: str, folder_prefix: str) -> bool:
    norm_prefix = "/" + normalize_folder_prefix(folder_prefix).lower()
    return path_lower.lower().startswith(norm_prefix)


def _build_alert_payload(
    *,
    incident_type: IncidentType,
    severity: str,
    path_lower: str,
    related_path_lower: str | None,
    file_id: str | None,
    expected_rev: str | None,
    observed_rev: str | None,
    expected_content_hash: str | None,
    observed_content_hash: str | None,
    details: str,
    timestamp: datetime,
) -> str:
    payload = {
        "alert_type": "dropbox_integrity_incident",
        "incident_type": incident_type,
        "severity": severity,
        "path_lower": path_lower,
        "related_path_lower": related_path_lower,
        "file_id": file_id,
        "expected_rev": expected_rev,
        "observed_rev": observed_rev,
        "expected_content_hash": expected_content_hash,
        "observed_content_hash": observed_content_hash,
        "details": details,
        "quarantined": True,
        "forwarding_blocked": True,
        "timestamp": timestamp.astimezone(timezone.utc).isoformat(),
    }
    return json.dumps(payload, ensure_ascii=True, separators=(",", ":"))


def _make_incident(
    *,
    incident_type: IncidentType,
    path_lower: str,
    details: str,
    now: datetime,
    related_path_lower: str | None = None,
    file_id: str | None = None,
    expected_rev: str | None = None,
    observed_rev: str | None = None,
    expected_content_hash: str | None = None,
    observed_content_hash: str | None = None,
    severity: str = "critical",
    epoch: str | None = None,
) -> IntegrityIncident:
    alert_json = _build_alert_payload(
        incident_type=incident_type,
        severity=severity,
        path_lower=path_lower,
        related_path_lower=related_path_lower,
        file_id=file_id,
        expected_rev=expected_rev,
        observed_rev=observed_rev,
        expected_content_hash=expected_content_hash,
        observed_content_hash=observed_content_hash,
        details=details,
        timestamp=now,
    )
    incident_key = (
        f"{incident_type}:{path_lower}:{related_path_lower or ''}:"
        f"{file_id or ''}:{expected_rev or ''}:{observed_rev or ''}:"
        f"{observed_content_hash or ''}:{epoch or ''}"
    )
    return IntegrityIncident(
        incident_key=incident_key,
        incident_type=incident_type,
        severity="critical" if severity == "critical" else "high",
        path_lower=path_lower,
        related_path_lower=related_path_lower,
        file_id=file_id,
        expected_rev=expected_rev,
        observed_rev=observed_rev,
        expected_content_hash=expected_content_hash,
        observed_content_hash=observed_content_hash,
        details=details,
        quarantined=True,
        alert_payload_json=alert_json,
        created_at=now,
    )


async def _list_all_pages(
    client: DropboxClient,
    folder_prefix: str,
    *,
    include_deleted: bool,
) -> tuple[list[DropboxEntry], str]:
    api_path = _api_folder_path(folder_prefix)
    page = await client.list_folder(api_path, recursive=True, include_deleted=include_deleted)
    entries = list(page.entries)
    cursor = page.cursor
    while page.has_more:
        page = await client.list_folder_continue(cursor)
        entries.extend(page.entries)
        cursor = page.cursor
    return entries, cursor


async def initialize_baseline(
    client: DropboxClient,
    store: SyncStore,
    *,
    folder_prefix: str = DEFAULT_FOLDER_PREFIX,
) -> BaselineInitResult:
    """Establish the initial append-only baseline idempotently without creating incidents."""
    if store.is_baseline_initialized():
        state = store.get_sync_state()
        return BaselineInitResult(
            initialized=False,
            already_initialized=True,
            files_recorded=len(store.list_tracked_files()),
            cursor=str(state["cursor"] or ""),
        )

    entries, cursor = await _list_all_pages(client, folder_prefix, include_deleted=False)
    now = _utc_now()
    tracked_files: list[TrackedFile] = []
    seen_paths: set[str] = set()

    for entry in entries:
        if entry.entry_type != "file":
            continue
        if not _is_under_prefix(entry.path_lower, folder_prefix):
            continue
        if entry.path_lower in seen_paths:
            continue
        seen_paths.add(entry.path_lower)
        tracked_files.append(
            TrackedFile(
                path_lower=entry.path_lower,
                path_display=entry.path_display,
                file_id=entry.file_id,
                rev=entry.rev,
                content_hash=entry.content_hash,
                size=entry.size,
                status="active",
                baseline_established_at=now,
                last_seen_at=now,
            )
        )

    created = store.initialize_baseline_atomically(
        folder_prefix=normalize_folder_prefix(folder_prefix),
        cursor=cursor,
        files=tracked_files,
        now=now,
    )
    if not created:
        state = store.get_sync_state()
        return BaselineInitResult(
            initialized=False,
            already_initialized=True,
            files_recorded=len(store.list_tracked_files()),
            cursor=str(state["cursor"] or ""),
        )

    logger.info(
        "Initialized Dropbox append-only baseline",
        extra={"files_recorded": len(tracked_files)},
    )
    return BaselineInitResult(
        initialized=True,
        already_initialized=False,
        files_recorded=len(tracked_files),
        cursor=cursor,
    )


def _same_file_version(existing: TrackedFile, entry: DropboxEntry) -> bool:
    if (
        existing.file_id is not None
        and entry.file_id is not None
        and existing.file_id != entry.file_id
    ):
        return False
    return existing.rev == entry.rev and existing.content_hash == entry.content_hash


async def process_entries(
    entries: Sequence[DropboxEntry],
    store: SyncStore,
    client: DropboxClient,
    *,
    folder_prefix: str = DEFAULT_FOLDER_PREFIX,
    max_markdown_bytes: int = 65536,
    new_cursor: str | None = None,
    job_id: int | None = None,
    complete_job: bool = False,
    detect_missing_from_full_listing: bool = False,
) -> ProcessEntriesResult:
    """Process Dropbox entries with append-only tamper detection and quarantine.

    Fails closed if baseline has not been initialized. Never publishes or stores
    markdown bodies. Commits tracked files, events, incidents, and cursor atomically.
    """
    if not store.is_baseline_initialized():
        raise BaselineNotInitializedError(
            "Baseline must be initialized before processing sync entries."
        )

    now = _utc_now()
    existing_by_path: dict[str, TrackedFile] = {
        item.path_lower: item for item in store.list_tracked_files()
    }
    existing_by_file_id: dict[str, TrackedFile] = {}
    for item in existing_by_path.values():
        if not item.file_id:
            continue
        prev = existing_by_file_id.get(item.file_id)
        if prev is None or (prev.status != "active" and item.status == "active"):
            existing_by_file_id[item.file_id] = item

    pending_inserts: dict[str, TrackedFile] = {}
    pending_updates: dict[str, TrackedFile] = {}
    processing_events: list[ProcessingEvent] = []
    incidents: list[IntegrityIncident] = []
    seen_incident_keys: set[str] = set()
    accepted_events: list[SanitizedProgressEvent] = []
    rejected_paths: list[str] = []
    unchanged_count = 0

    deleted_entries = [e for e in entries if e.entry_type == "deleted"]
    file_entries = [e for e in entries if e.entry_type == "file"]
    deleted_paths_in_batch = {e.path_lower for e in deleted_entries}
    handled_deleted_paths: set[str] = set()
    seen_full_scan_paths: set[str] = set()

    def _current_tracked(path_lower: str) -> TrackedFile | None:
        return (
            pending_updates.get(path_lower)
            or pending_inserts.get(path_lower)
            or existing_by_path.get(path_lower)
        )

    def _record_incident(inc: IntegrityIncident) -> None:
        if inc.incident_key in seen_incident_keys:
            return
        if store.has_incident_key(inc.incident_key):
            return
        seen_incident_keys.add(inc.incident_key)
        incidents.append(inc)

    def _drop_tentative_acceptance(path_lower: str) -> None:
        accepted_events[:] = [ev for ev in accepted_events if ev.source_path.lower() != path_lower]
        processing_events[:] = [
            ev
            for ev in processing_events
            if not (ev.path_lower == path_lower and ev.event_type == "progress_update")
        ]

    def _quarantine_tracked(path_lower: str, base_record: TrackedFile) -> None:
        _drop_tentative_acceptance(path_lower)
        quarantined_row = base_record.model_copy(
            update={"status": "quarantined", "last_seen_at": now}
        )
        if path_lower in existing_by_path:
            pending_updates[path_lower] = quarantined_row
        else:
            pending_inserts[path_lower] = quarantined_row
            pending_updates.pop(path_lower, None)

    for entry in file_entries:
        path_lower = entry.path_lower
        seen_full_scan_paths.add(path_lower)

        if not _is_under_prefix(path_lower, folder_prefix):
            processing_events.append(
                ProcessingEvent(
                    job_id=job_id,
                    event_type="rejected_update",
                    path_lower=path_lower,
                    file_id=entry.file_id,
                    rev=entry.rev,
                    content_hash=entry.content_hash,
                    status="rejected",
                    error_code="outside_approved_prefix",
                    created_at=now,
                )
            )
            rejected_paths.append(path_lower)
            continue

        # 0. Idempotent check: already-quarantined exact file version at this path.
        existing_at_path = _current_tracked(path_lower)
        if (
            existing_at_path is not None
            and existing_at_path.status == "quarantined"
            and _same_file_version(existing_at_path, entry)
        ):
            unchanged_count += 1
            if path_lower in existing_by_path:
                pending_updates[path_lower] = existing_at_path.model_copy(
                    update={"last_seen_at": now}
                )
            continue

        # 1. Check rename first: same file_id appearing at a different path.
        existing_for_id = existing_by_file_id.get(entry.file_id) if entry.file_id else None
        if existing_for_id is not None and existing_for_id.path_lower != path_lower:
            old_path = existing_for_id.path_lower
            if old_path in deleted_paths_in_batch:
                handled_deleted_paths.add(old_path)

            inc = _make_incident(
                incident_type="historical_renamed",
                path_lower=old_path,
                related_path_lower=path_lower,
                file_id=entry.file_id,
                expected_rev=existing_for_id.rev,
                observed_rev=entry.rev,
                expected_content_hash=existing_for_id.content_hash,
                observed_content_hash=entry.content_hash,
                details=(f"Historical tracked file moved/renamed from {old_path} to {path_lower}."),
                now=now,
                epoch=(
                    existing_for_id.rebaselined_at.isoformat()
                    if existing_for_id.rebaselined_at
                    else existing_for_id.baseline_established_at.isoformat()
                ),
            )
            _record_incident(inc)
            logger.warning(
                "Detected historical file rename; quarantining",
                extra={"path_lower": old_path, "related_path_lower": path_lower},
            )

            _quarantine_tracked(old_path, existing_for_id)

            quarantined_new = TrackedFile(
                path_lower=path_lower,
                path_display=entry.path_display,
                file_id=entry.file_id,
                rev=entry.rev,
                content_hash=entry.content_hash,
                size=entry.size,
                status="quarantined",
                baseline_established_at=existing_for_id.baseline_established_at,
                last_seen_at=now,
            )
            _quarantine_tracked(path_lower, quarantined_new)

            processing_events.append(
                ProcessingEvent(
                    job_id=job_id,
                    event_type="quarantined_tamper",
                    path_lower=path_lower,
                    file_id=entry.file_id,
                    rev=entry.rev,
                    content_hash=entry.content_hash,
                    status="quarantined",
                    error_code="historical_renamed",
                    created_at=now,
                )
            )
            continue

        # 2. Check existing tracked file at the same path_lower.
        existing = _current_tracked(path_lower)
        if existing is not None:
            if (
                existing.file_id is not None
                and entry.file_id is not None
                and existing.file_id != entry.file_id
            ):
                if path_lower in deleted_paths_in_batch:
                    handled_deleted_paths.add(path_lower)
                inc = _make_incident(
                    incident_type="unexpected_baseline_mismatch",
                    path_lower=path_lower,
                    file_id=entry.file_id,
                    expected_rev=existing.rev,
                    observed_rev=entry.rev,
                    expected_content_hash=existing.content_hash,
                    observed_content_hash=entry.content_hash,
                    details=(
                        f"File ID collision/replacement at {path_lower}: "
                        f"expected {existing.file_id}, observed {entry.file_id}."
                    ),
                    now=now,
                    epoch=(
                        existing.rebaselined_at.isoformat()
                        if existing.rebaselined_at
                        else existing.baseline_established_at.isoformat()
                    ),
                )
                _record_incident(inc)
                _quarantine_tracked(path_lower, existing)
                processing_events.append(
                    ProcessingEvent(
                        job_id=job_id,
                        event_type="quarantined_tamper",
                        path_lower=path_lower,
                        file_id=entry.file_id,
                        rev=entry.rev,
                        content_hash=entry.content_hash,
                        status="quarantined",
                        error_code="unexpected_baseline_mismatch",
                        created_at=now,
                    )
                )
                continue

            if existing.status != "deleted" and _same_file_version(existing, entry):
                unchanged_count += 1
                pending_updates[path_lower] = existing.model_copy(update={"last_seen_at": now})
                continue

            if path_lower in deleted_paths_in_batch:
                handled_deleted_paths.add(path_lower)
            incident_type: IncidentType = (
                "unexpected_baseline_mismatch"
                if existing.status == "deleted"
                else "historical_modified"
            )
            inc = _make_incident(
                incident_type=incident_type,
                path_lower=path_lower,
                file_id=entry.file_id or existing.file_id,
                expected_rev=existing.rev,
                observed_rev=entry.rev,
                expected_content_hash=existing.content_hash,
                observed_content_hash=entry.content_hash,
                details=(
                    f"Historical tracked file changed at {path_lower} "
                    f"(expected rev={existing.rev}, observed rev={entry.rev})."
                ),
                now=now,
                epoch=(
                    existing.rebaselined_at.isoformat()
                    if existing.rebaselined_at
                    else existing.baseline_established_at.isoformat()
                ),
            )
            _record_incident(inc)
            logger.warning(
                "Detected historical file modification; quarantining",
                extra={"path_lower": path_lower, "incident_type": incident_type},
            )
            _quarantine_tracked(path_lower, existing)
            processing_events.append(
                ProcessingEvent(
                    job_id=job_id,
                    event_type="quarantined_tamper",
                    path_lower=path_lower,
                    file_id=entry.file_id,
                    rev=entry.rev,
                    content_hash=entry.content_hash,
                    status="quarantined",
                    error_code=incident_type,
                    created_at=now,
                )
            )
            continue

        # 3. Genuinely new file under approved prefix -> download, validate, discard body.
        try:
            raw_bytes = await client.download_file(entry.path_lower)
        except DropboxNotFoundError:
            rejected_paths.append(path_lower)
            processing_events.append(
                ProcessingEvent(
                    job_id=job_id,
                    event_type="rejected_update",
                    path_lower=path_lower,
                    file_id=entry.file_id,
                    rev=entry.rev,
                    content_hash=entry.content_hash,
                    status="rejected",
                    error_code="missing_during_download",
                    created_at=now,
                )
            )
            logger.warning(
                "File disappeared on Dropbox before download completed during sync",
                extra={"path_lower": path_lower},
            )
            continue
        try:
            validated = validate_progress_markdown(
                entry.path_display,
                raw_bytes,
                allowed_prefix=folder_prefix,
                max_bytes=max_markdown_bytes,
            )
        except MarkdownValidationError as exc:
            rejected_paths.append(path_lower)
            processing_events.append(
                ProcessingEvent(
                    job_id=job_id,
                    event_type="rejected_update",
                    path_lower=path_lower,
                    file_id=entry.file_id,
                    rev=entry.rev,
                    content_hash=entry.content_hash,
                    status="rejected",
                    error_code=exc.error_code,
                    created_at=now,
                )
            )
            logger.warning(
                "Rejected invalid progress markdown update",
                extra={"path_lower": path_lower, "error_code": exc.error_code},
            )
            continue

        event_obj = build_sanitized_progress_event(
            validated,
            source_path=entry.path_display,
            file_id=entry.file_id,
            rev=entry.rev,
            content_hash=entry.content_hash,
            recorded_at=now,
        )
        accepted_events.append(event_obj)
        new_tracked = TrackedFile(
            path_lower=path_lower,
            path_display=entry.path_display,
            file_id=entry.file_id,
            rev=entry.rev,
            content_hash=entry.content_hash,
            size=entry.size,
            status="active",
            baseline_established_at=now,
            last_seen_at=now,
        )
        pending_inserts[path_lower] = new_tracked
        if entry.file_id:
            existing_by_file_id[entry.file_id] = new_tracked

        processing_events.append(
            ProcessingEvent(
                job_id=job_id,
                event_type="progress_update",
                path_lower=path_lower,
                file_id=entry.file_id,
                rev=entry.rev,
                content_hash=entry.content_hash,
                status="processed",
                item_id=event_obj.item_id,
                sanitized_payload_json=event_obj.model_dump_json(),
                created_at=now,
            )
        )

    # 4. Handle deleted entries not already paired as renames or same-batch collisions.
    for entry in deleted_entries:
        path_lower = entry.path_lower
        if path_lower in handled_deleted_paths:
            continue
        existing = _current_tracked(path_lower)
        if existing is None:
            continue
        inc = _make_incident(
            incident_type="historical_deleted",
            path_lower=path_lower,
            file_id=existing.file_id,
            expected_rev=existing.rev,
            expected_content_hash=existing.content_hash,
            details=f"Historical tracked file deleted at {path_lower}.",
            now=now,
            epoch=(
                existing.rebaselined_at.isoformat()
                if existing.rebaselined_at
                else existing.baseline_established_at.isoformat()
            ),
        )
        _record_incident(inc)
        logger.warning(
            "Detected historical file deletion; quarantining",
            extra={"path_lower": path_lower},
        )
        _quarantine_tracked(path_lower, existing)
        processing_events.append(
            ProcessingEvent(
                job_id=job_id,
                event_type="quarantined_tamper",
                path_lower=path_lower,
                file_id=existing.file_id,
                rev=existing.rev,
                content_hash=existing.content_hash,
                status="quarantined",
                error_code="historical_deleted",
                created_at=now,
            )
        )

    # 5. During full-scan cursor recovery, detect active tracked files missing from listing.
    if detect_missing_from_full_listing:
        for path_lower, existing in existing_by_path.items():
            if existing.status != "active":
                continue
            if path_lower in seen_full_scan_paths:
                continue
            if path_lower in pending_updates:
                continue
            inc = _make_incident(
                incident_type="historical_deleted",
                path_lower=path_lower,
                file_id=existing.file_id,
                expected_rev=existing.rev,
                expected_content_hash=existing.content_hash,
                details=(
                    f"Historical active file {path_lower} missing during cursor recovery scan."
                ),
                now=now,
                epoch=(
                    existing.rebaselined_at.isoformat()
                    if existing.rebaselined_at
                    else existing.baseline_established_at.isoformat()
                ),
            )
            _record_incident(inc)
            _quarantine_tracked(path_lower, existing)
            processing_events.append(
                ProcessingEvent(
                    job_id=job_id,
                    event_type="quarantined_tamper",
                    path_lower=path_lower,
                    file_id=existing.file_id,
                    rev=existing.rev,
                    content_hash=existing.content_hash,
                    status="quarantined",
                    error_code="historical_deleted",
                    created_at=now,
                )
            )

    store.commit_sync_batch(
        new_cursor=new_cursor,
        tracked_inserts=list(pending_inserts.values()),
        tracked_updates=list(pending_updates.values()),
        processing_events=processing_events,
        incidents=incidents,
        job_id=job_id,
        complete_job=complete_job,
        now=now,
    )

    return ProcessEntriesResult(
        accepted_events=accepted_events,
        incidents=incidents,
        rejected_paths=rejected_paths,
        unchanged_count=unchanged_count,
    )


async def manual_rebaseline(
    client: DropboxClient,
    store: SyncStore,
    *,
    provided_secret: str,
    expected_secret: str,
    actor: str,
    reason: str,
    folder_prefix: str = DEFAULT_FOLDER_PREFIX,
) -> RebaselineResult:
    """Explicitly authorize and execute a manual rebaseline with audit logging."""
    if not expected_secret or not provided_secret:
        raise UnauthorizedRebaselineError("Rebaseline secret is missing or not configured.")
    if not hmac.compare_digest(
        provided_secret.encode("utf-8"),
        expected_secret.encode("utf-8"),
    ):
        raise UnauthorizedRebaselineError("Invalid rebaseline secret.")

    clean_actor = actor.strip()
    clean_reason = reason.strip()
    if not clean_actor:
        raise ValueError("actor must be non-empty.")
    if not clean_reason:
        raise ValueError("reason must be non-empty.")

    entries, cursor = await _list_all_pages(client, folder_prefix, include_deleted=False)
    now = _utc_now()
    files: list[TrackedFile] = []
    seen_paths: set[str] = set()

    for entry in entries:
        if entry.entry_type != "file":
            continue
        if not _is_under_prefix(entry.path_lower, folder_prefix):
            continue
        if entry.path_lower in seen_paths:
            continue
        seen_paths.add(entry.path_lower)
        files.append(
            TrackedFile(
                path_lower=entry.path_lower,
                path_display=entry.path_display,
                file_id=entry.file_id,
                rev=entry.rev,
                content_hash=entry.content_hash,
                size=entry.size,
                status="active",
                baseline_established_at=now,
                last_seen_at=now,
                rebaselined_at=now,
            )
        )

    count = store.apply_rebaseline_atomically(
        folder_prefix=normalize_folder_prefix(folder_prefix),
        new_cursor=cursor,
        files=files,
        actor=clean_actor,
        reason=clean_reason,
        now=now,
    )
    logger.info(
        "Manual Dropbox rebaseline completed",
        extra={"actor": clean_actor, "files_rebaselined": count},
    )
    return RebaselineResult(
        actor=clean_actor,
        reason=clean_reason,
        files_rebaselined=count,
        cursor=cursor,
    )
