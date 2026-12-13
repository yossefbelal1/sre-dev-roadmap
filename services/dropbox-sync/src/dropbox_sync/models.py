"""Typed domain models for dropbox-sync (never storing markdown bodies)."""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

DropboxEntryType = Literal["file", "folder", "deleted"]
WebhookJobStatus = Literal["pending", "processing", "completed", "failed", "dead_letter"]
OutboxDispatchState = Literal["pending", "dispatched", "dead_letter"]
MasterProfileWriteState = Literal["pending", "appended", "already_recorded", "dead_letter"]
TrackedFileStatus = Literal["active", "quarantined", "deleted"]
IncidentType = Literal[
    "historical_modified",
    "historical_deleted",
    "historical_renamed",
    "unexpected_baseline_mismatch",
]
IncidentSeverity = Literal["high", "critical"]
WatchdogStatus = Literal["healthy", "degraded"]


class DropboxEntry(BaseModel):
    """Normalized metadata entry returned by Dropbox list_folder endpoints."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    entry_type: DropboxEntryType
    name: str
    path_lower: str
    path_display: str
    file_id: str | None = None
    rev: str | None = None
    content_hash: str | None = None
    size: int | None = None
    server_modified: datetime | None = None


class DropboxListFolderResult(BaseModel):
    """Paginated response from Dropbox list_folder / list_folder/continue."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    entries: list[DropboxEntry] = Field(default_factory=list)
    cursor: str
    has_more: bool = False


class WebhookJob(BaseModel):
    """Persisted webhook notification work item."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    id: int
    delivery_key: str
    account_ids: list[str]
    payload_sha256: str
    status: WebhookJobStatus
    attempts: int
    next_run_at: datetime
    locked_at: datetime | None = None
    last_error: str | None = None
    created_at: datetime
    updated_at: datetime


class TrackedFile(BaseModel):
    """Append-only baseline record for a tracked Dropbox progress file."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    path_lower: str
    path_display: str
    file_id: str | None = None
    rev: str | None = None
    content_hash: str | None = None
    size: int | None = None
    status: TrackedFileStatus = "active"
    baseline_established_at: datetime
    last_seen_at: datetime
    rebaselined_at: datetime | None = None


class ProcessingEvent(BaseModel):
    """Sanitized processing ledger row (never contains markdown body)."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    id: int | None = None
    event_key: str = ""
    job_id: int | None = None
    event_type: str
    path_lower: str
    file_id: str | None = None
    rev: str | None = None
    content_hash: str | None = None
    status: str
    item_id: str | None = None
    sanitized_payload_json: str | None = None
    error_code: str | None = None
    created_at: datetime

    @model_validator(mode="after")
    def _ensure_event_key(self) -> ProcessingEvent:
        if not self.event_key:
            default_key = (
                f"{self.file_id or ''}:{self.rev or ''}:"
                f"{self.event_type}:{self.path_lower}:{self.error_code or ''}"
            )
            object.__setattr__(self, "event_key", default_key)
        return self


class IntegrityIncident(BaseModel):
    """Append-only tamper/integrity incident record (never contains markdown body)."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    id: int | None = None
    incident_key: str = ""
    incident_type: IncidentType
    severity: IncidentSeverity = "critical"
    path_lower: str
    related_path_lower: str | None = None
    file_id: str | None = None
    expected_rev: str | None = None
    observed_rev: str | None = None
    expected_content_hash: str | None = None
    observed_content_hash: str | None = None
    details: str
    quarantined: bool = True
    alert_payload_json: str
    created_at: datetime

    @model_validator(mode="after")
    def _ensure_incident_key(self) -> IntegrityIncident:
        if not self.incident_key:
            default_key = (
                f"{self.incident_type}:{self.path_lower}:"
                f"{self.related_path_lower or ''}:{self.file_id or ''}:"
                f"{self.expected_rev or ''}:{self.observed_rev or ''}:"
                f"{self.observed_content_hash or ''}"
            )
            object.__setattr__(self, "incident_key", default_key)
        return self


class SanitizedProgressEvent(BaseModel):
    """Validated public-safe progress update event (frontmatter only, zero body)."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    item_id: str
    status: str
    updated_at: str
    summary: str
    evidence_url: str | None = None
    confirm_completed: bool = False
    source_path: str
    file_id: str | None = None
    rev: str | None = None
    content_hash: str | None = None
    recorded_at: datetime


class GitHubOutboxItem(BaseModel):
    """Transactional outbox row representing a pending/dispatched workflow_dispatch."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    id: int
    event_key: str
    processing_event_id: int | None = None
    item_id: str
    status: str
    evidence_url: str | None = None
    notes: str
    confirm_completed: bool = False
    dispatch_state: OutboxDispatchState
    attempts: int
    next_attempt_at: datetime
    last_error: str | None = None
    dispatched_at: datetime | None = None
    created_at: datetime
    updated_at: datetime


class MasterProfileOutboxItem(BaseModel):
    """Transactional outbox row representing a pending/appended Master Profile update."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    id: int
    event_key: str
    processing_event_id: int | None = None
    item_id: str
    status: str
    updated_at_iso: str
    evidence_url: str | None = None
    notes: str
    confirm_completed: bool = False
    source_path: str
    file_id: str | None = None
    rev: str | None = None
    content_hash: str | None = None
    recorded_at: datetime
    write_state: MasterProfileWriteState
    attempts: int
    next_attempt_at: datetime
    last_error: str | None = None
    written_rev: str | None = None
    written_content_hash: str | None = None
    written_at: datetime | None = None
    created_at: datetime
    updated_at: datetime

    def to_sanitized_event(self) -> SanitizedProgressEvent:
        """Convert this durable outbox row back into a SanitizedProgressEvent."""
        return SanitizedProgressEvent(
            item_id=self.item_id,
            status=self.status,
            updated_at=self.updated_at_iso,
            summary=self.notes,
            evidence_url=self.evidence_url,
            confirm_completed=self.confirm_completed,
            source_path=self.source_path,
            file_id=self.file_id,
            rev=self.rev,
            content_hash=self.content_hash,
            recorded_at=self.recorded_at,
        )


class WatchdogAlertState(BaseModel):
    """Persisted deduplication and cooldown state for watchdog alerts."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    alert_key: str
    status: WatchdogStatus
    fingerprint: str
    last_alert_at: datetime | None = None
    last_recovered_at: datetime | None = None
    last_evaluated_at: datetime
    consecutive_degraded_runs: int = 0
    updated_at: datetime
