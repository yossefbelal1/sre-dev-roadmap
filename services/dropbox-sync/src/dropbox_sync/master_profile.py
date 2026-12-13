"""Revision-aware, append-only Dropbox Master Profile writer with post-write verification."""

from __future__ import annotations

import hashlib
import logging
from dataclasses import dataclass
from typing import Literal

from dropbox_sync.dropbox_client import (
    DropboxConflictError,
    DropboxReadWriteClient,
)
from dropbox_sync.models import SanitizedProgressEvent

logger = logging.getLogger("dropbox_sync.master_profile")

INTENDED_MASTER_PROFILE_PATH = "/Documents/Youssef-Kamel-DevOps-Master-Profile.md"
DROPBOX_CONTENT_HASH_BLOCK_SIZE = 4 * 1024 * 1024


class MasterProfileError(RuntimeError):
    """Base error for Master Profile append and verification operations."""


class MasterProfilePathError(MasterProfileError, ValueError):
    """Raised when configured Master Profile path is missing, malformed, or unintended."""


class MasterProfileConflictError(MasterProfileError):
    """Raised when revision conflicts persist beyond allowed retry attempts."""


class MasterProfileVerificationError(MasterProfileError):
    """Raised when post-upload download verification detects mismatch or loss."""


@dataclass(frozen=True)
class MasterProfileAppendResult:
    """Immutable outcome of a Master Profile append attempt."""

    status: Literal["appended", "already_recorded"]
    event_key: str
    path_display: str
    file_id: str | None
    previous_rev: str
    new_rev: str
    content_hash: str
    attempts: int


def compute_dropbox_content_hash(data: bytes) -> str:
    """Compute official Dropbox 4 MiB chunked SHA-256 content_hash hex digest."""
    if not isinstance(data, bytes):
        raise TypeError("data must be bytes.")
    if not data:
        empty_block = hashlib.sha256(b"").digest()
        return hashlib.sha256(empty_block).hexdigest()

    block_hashes = bytearray()
    for offset in range(0, len(data), DROPBOX_CONTENT_HASH_BLOCK_SIZE):
        chunk = data[offset : offset + DROPBOX_CONTENT_HASH_BLOCK_SIZE]
        block_hashes.extend(hashlib.sha256(chunk).digest())
    return hashlib.sha256(bytes(block_hashes)).hexdigest()


def build_event_key(event: SanitizedProgressEvent) -> str:
    """Return a deterministic unique idempotency key for a SanitizedProgressEvent."""
    identity = event.file_id or event.source_path.lower()
    rev_part = event.rev or event.updated_at
    return f"{identity}:{rev_part}:{event.item_id}:{event.status}"


def build_event_marker(event_key: str) -> str:
    """Return the hidden Markdown idempotency comment embedded in appended entries."""
    return f"<!-- sre-dev-event:{event_key} -->"


def format_master_profile_entry(event: SanitizedProgressEvent) -> str:
    """Render a deterministic, append-only Markdown block from a validated progress event."""
    event_key = build_event_key(event)
    marker = build_event_marker(event_key)
    lines = [
        "---",
        "",
        marker,
        f"### Progress Sync Update — {event.updated_at} (`{event.item_id}` -> `{event.status}`)",
        "",
        f"- **Updated At:** `{event.updated_at}`",
        f"- **Item ID:** `{event.item_id}`",
        f"- **Status:** `{event.status}`",
        f"- **Confirm Completed:** `{str(event.confirm_completed).lower()}`",
        f"- **Source Record:** `{event.source_path}`",
        f"- **Summary:** {event.summary}",
    ]
    if event.evidence_url:
        lines.append(f"- **Evidence URL:** {event.evidence_url}")
    lines.append("")
    return "\n".join(lines)


def build_appended_master_profile_bytes(
    existing_bytes: bytes,
    event: SanitizedProgressEvent,
) -> tuple[bytes, str, bool]:
    """Append event entry preserving existing bytes verbatim; detect duplicate idempotently.

    Returns (resulting_bytes, event_key, already_recorded).
    """
    event_key = build_event_key(event)
    marker = build_event_marker(event_key)
    try:
        existing_text = existing_bytes.decode("utf-8", errors="strict")
    except UnicodeDecodeError as exc:
        raise MasterProfileVerificationError("Existing Master Profile is not valid UTF-8.") from exc

    if marker in existing_text:
        return existing_bytes, event_key, True

    entry_text = format_master_profile_entry(event)
    if not existing_bytes:
        separator = b""
    elif existing_bytes.endswith(b"\n"):
        separator = b"\n"
    else:
        separator = b"\n\n"

    updated_bytes = existing_bytes + separator + entry_text.encode("utf-8")
    return updated_bytes, event_key, False


def _normalize_dropbox_md_path(path: str, *, field_name: str) -> str:
    if not isinstance(path, str) or not path.strip():
        raise MasterProfilePathError(f"{field_name} must be a non-empty Dropbox Markdown path.")
    if "\x00" in path or "\\" in path or any(ord(ch) < 32 for ch in path):
        raise MasterProfilePathError(
            f"{field_name} contains invalid characters or backslashes: {path!r}."
        )
    segments = path.strip().lstrip("/").split("/")
    if any(seg in {"", ".", ".."} for seg in segments):
        raise MasterProfilePathError(
            f"{field_name} contains empty or path-traversal segments: {path!r}."
        )
    filename = segments[-1]
    if not filename.lower().endswith(".md") or len(filename) <= 3:
        raise MasterProfilePathError(f"{field_name} must point to a .md Markdown file: {path!r}.")
    return "/" + "/".join(segments)


def validate_master_profile_path(
    profile_path: str,
    *,
    expected_path: str = INTENDED_MASTER_PROFILE_PATH,
) -> str:
    """Validate an explicit profile_path against the intended Dropbox Master Profile path."""
    canonical = _normalize_dropbox_md_path(profile_path, field_name="profile_path")
    expected_canonical = _normalize_dropbox_md_path(expected_path, field_name="expected_path")
    if canonical.lower() != expected_canonical.lower():
        raise MasterProfilePathError(
            f"Refusing profile_path {canonical!r}: must match intended path {expected_canonical!r}."
        )
    return canonical


class MasterProfileWriter:
    """Revision-aware append-only writer for Dropbox Master Profile with verification."""

    def __init__(
        self,
        client: DropboxReadWriteClient,
        *,
        profile_path: str,
        expected_profile_path: str = INTENDED_MASTER_PROFILE_PATH,
        max_conflict_retries: int = 3,
    ) -> None:
        if max_conflict_retries < 1:
            raise ValueError("max_conflict_retries must be >= 1.")
        self._client = client
        self._profile_path = validate_master_profile_path(
            profile_path,
            expected_path=expected_profile_path,
        )
        self._max_conflict_retries = max_conflict_retries

    @property
    def profile_path(self) -> str:
        """Return configured Dropbox Master Profile path."""
        return self._profile_path

    async def append_progress_event(
        self,
        event: SanitizedProgressEvent,
    ) -> MasterProfileAppendResult:
        """Append one validated progress event safely with rev lock and post-write verification."""
        for attempt in range(1, self._max_conflict_retries + 1):
            current_entry, existing_bytes = await self._client.download_file_with_metadata(
                self._profile_path
            )
            current_rev = (current_entry.rev or "").strip()
            if not current_rev:
                raise MasterProfileVerificationError(
                    "Downloaded Master Profile metadata missing authoritative rev."
                )

            expected_existing_hash = compute_dropbox_content_hash(existing_bytes)
            if current_entry.content_hash and current_entry.content_hash != expected_existing_hash:
                raise MasterProfileVerificationError(
                    "Pre-write Dropbox content_hash check failed on downloaded Master Profile."
                )

            updated_bytes, event_key, already_recorded = build_appended_master_profile_bytes(
                existing_bytes,
                event,
            )
            if already_recorded:
                logger.info(
                    "Master Profile already contains progress event",
                    extra={"event_key": event_key, "rev": current_rev},
                )
                return MasterProfileAppendResult(
                    status="already_recorded",
                    event_key=event_key,
                    path_display=current_entry.path_display,
                    file_id=current_entry.file_id,
                    previous_rev=current_rev,
                    new_rev=current_rev,
                    content_hash=expected_existing_hash,
                    attempts=attempt,
                )

            expected_new_hash = compute_dropbox_content_hash(updated_bytes)
            try:
                uploaded_entry = await self._client.upload_file(
                    self._profile_path,
                    updated_bytes,
                    rev=current_rev,
                    autorename=False,
                    strict_conflict=True,
                    mute=True,
                )
            except DropboxConflictError:
                logger.warning(
                    "Revision conflict updating Master Profile; refreshing latest revision",
                    extra={
                        "event_key": event_key,
                        "stale_rev": current_rev,
                        "attempt": attempt,
                        "max_attempts": self._max_conflict_retries,
                    },
                )
                if attempt >= self._max_conflict_retries:
                    raise MasterProfileConflictError(
                        f"Exceeded max_conflict_retries ({self._max_conflict_retries}) "
                        f"appending {event_key}."
                    ) from None
                continue

            await self._verify_post_upload(
                previous_entry_rev=current_rev,
                previous_file_id=current_entry.file_id,
                previous_path_lower=current_entry.path_lower,
                existing_bytes=existing_bytes,
                expected_bytes=updated_bytes,
                expected_hash=expected_new_hash,
                uploaded_entry=uploaded_entry,
                event_marker=build_event_marker(event_key),
            )

            logger.info(
                "Appended progress event to Master Profile and verified integrity",
                extra={
                    "event_key": event_key,
                    "previous_rev": current_rev,
                    "new_rev": uploaded_entry.rev,
                    "attempts": attempt,
                },
            )
            return MasterProfileAppendResult(
                status="appended",
                event_key=event_key,
                path_display=uploaded_entry.path_display,
                file_id=uploaded_entry.file_id,
                previous_rev=current_rev,
                new_rev=uploaded_entry.rev or "",
                content_hash=expected_new_hash,
                attempts=attempt,
            )

        raise MasterProfileConflictError("Unexpected exit from Master Profile conflict retry loop.")

    async def _verify_post_upload(
        self,
        *,
        previous_entry_rev: str,
        previous_file_id: str | None,
        previous_path_lower: str,
        existing_bytes: bytes,
        expected_bytes: bytes,
        expected_hash: str,
        uploaded_entry: object,
        event_marker: str,
    ) -> None:
        from dropbox_sync.models import DropboxEntry

        assert isinstance(uploaded_entry, DropboxEntry)
        verified_entry, verified_bytes = await self._client.download_file_with_metadata(
            self._profile_path
        )

        if verified_bytes != expected_bytes:
            raise MasterProfileVerificationError(
                "Post-upload downloaded bytes do not match uploaded Master Profile payload."
            )
        if not verified_bytes.startswith(existing_bytes):
            raise MasterProfileVerificationError(
                "Post-upload verification failed: prior Master Profile bytes were altered."
            )
        if event_marker.encode("utf-8") not in verified_bytes:
            raise MasterProfileVerificationError(
                "Post-upload verification failed: appended event marker missing."
            )

        actual_hash = compute_dropbox_content_hash(verified_bytes)
        if actual_hash != expected_hash:
            raise MasterProfileVerificationError(
                f"Post-upload Dropbox content_hash mismatch: {actual_hash} != {expected_hash}."
            )
        if uploaded_entry.content_hash and uploaded_entry.content_hash != expected_hash:
            raise MasterProfileVerificationError(
                "Upload response content_hash does not match Dropbox content_hash."
            )
        if verified_entry.content_hash and verified_entry.content_hash != expected_hash:
            raise MasterProfileVerificationError(
                "Post-upload download metadata content_hash does not match Dropbox content_hash."
            )

        new_rev = (uploaded_entry.rev or "").strip()
        if not new_rev or verified_entry.rev != new_rev:
            raise MasterProfileVerificationError(
                f"Post-upload rev mismatch: verified={verified_entry.rev!r} uploaded={new_rev!r}."
            )
        if new_rev == previous_entry_rev:
            raise MasterProfileVerificationError(
                "Post-upload revision did not advance after Master Profile write."
            )

        if verified_entry.path_lower != previous_path_lower:
            raise MasterProfileVerificationError(
                f"Post-upload path changed unexpectedly: {verified_entry.path_lower!r}."
            )
        if (
            previous_file_id is not None
            and verified_entry.file_id is not None
            and verified_entry.file_id != previous_file_id
        ):
            raise MasterProfileVerificationError(
                f"Post-upload identity changed: {verified_entry.file_id!r} != {previous_file_id!r}."
            )
