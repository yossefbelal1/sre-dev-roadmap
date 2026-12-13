"""Unit tests for Dropbox Master Profile revision-locked writer and HTTP client extensions."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from datetime import datetime, timezone

import httpx
import pytest

from dropbox_sync.dropbox_client import (
    DropboxConflictError,
    DropboxTransientError,
    HttpxDropboxClient,
)
from dropbox_sync.master_profile import (
    DROPBOX_CONTENT_HASH_BLOCK_SIZE,
    INTENDED_MASTER_PROFILE_PATH,
    MasterProfileConflictError,
    MasterProfilePathError,
    MasterProfileVerificationError,
    MasterProfileWriter,
    build_event_key,
    build_event_marker,
    compute_dropbox_content_hash,
)
from dropbox_sync.models import DropboxEntry, DropboxListFolderResult, SanitizedProgressEvent


def _make_event(
    *,
    item_id: str = "sec-2-8",
    status: str = "Studied",
    rev: str = "rev-src-001",
    file_id: str = "id:src-001",
    evidence_url: str | None = None,
) -> SanitizedProgressEvent:
    return SanitizedProgressEvent(
        item_id=item_id,
        status=status,
        updated_at="2026-12-13",
        summary=f"Validated progress update for {item_id} -> {status}.",
        evidence_url=evidence_url,
        confirm_completed=(status == "Completed"),
        source_path="/Documents/Progress Updates/2026-12-13-test-event.md",
        file_id=file_id,
        rev=rev,
        content_hash="abc123",
        recorded_at=datetime(2026, 12, 13, 1, 0, 0, tzinfo=timezone.utc),
    )


@dataclass
class FakeReadWriteDropboxClient:
    """In-memory mock implementing DropboxReadWriteClient with revision-lock semantics."""

    path_display: str = INTENDED_MASTER_PROFILE_PATH
    file_id: str = "id:master-profile-001"
    rev: str = "rev-001"
    content: bytes = b"# Master Profile\n\n## Section 1\nHistorical record intact.\n"
    always_conflict: bool = False
    fail_upload_with: Exception | None = None
    concurrent_append_on_first_upload: bytes | None = None
    corrupt_post_download_entry: DropboxEntry | None = None
    corrupt_post_download_bytes: bytes | None = None
    upload_calls: list[dict[str, object]] = field(default_factory=list)
    download_calls: int = 0
    _upload_attempt_counter: int = 0

    def _current_entry(self) -> DropboxEntry:
        return DropboxEntry(
            entry_type="file",
            name=self.path_display.rsplit("/", 1)[-1],
            path_lower=self.path_display.lower(),
            path_display=self.path_display,
            file_id=self.file_id,
            rev=self.rev,
            content_hash=compute_dropbox_content_hash(self.content),
            size=len(self.content),
            server_modified=datetime(2026, 12, 13, 1, 0, 0, tzinfo=timezone.utc),
        )

    async def list_folder(
        self,
        path: str,
        *,
        recursive: bool = True,
        include_deleted: bool = True,
    ) -> DropboxListFolderResult:
        raise NotImplementedError

    async def list_folder_continue(self, cursor: str) -> DropboxListFolderResult:
        raise NotImplementedError

    async def download_file(self, path: str) -> bytes:
        _, data = await self.download_file_with_metadata(path)
        return data

    async def download_file_with_metadata(self, path: str) -> tuple[DropboxEntry, bytes]:
        self.download_calls += 1
        if self._upload_attempt_counter > 0 and self.corrupt_post_download_bytes is not None:
            entry = self.corrupt_post_download_entry or self._current_entry()
            return entry, self.corrupt_post_download_bytes
        if self._upload_attempt_counter > 0 and self.corrupt_post_download_entry is not None:
            return self.corrupt_post_download_entry, self.content
        return self._current_entry(), self.content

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
        self._upload_attempt_counter += 1
        self.upload_calls.append(
            {
                "path": path,
                "rev": rev,
                "autorename": autorename,
                "strict_conflict": strict_conflict,
                "mute": mute,
                "size": len(content),
            }
        )
        if self.fail_upload_with is not None:
            raise self.fail_upload_with
        if self.always_conflict:
            raise DropboxConflictError("409 path/conflict/file")

        if self._upload_attempt_counter == 1 and self.concurrent_append_on_first_upload is not None:
            self.content = self.content + self.concurrent_append_on_first_upload
            self.rev = "rev-concurrent-002"
            raise DropboxConflictError("409 path/conflict/file")

        if rev != self.rev:
            raise DropboxConflictError(f"Stale revision {rev} != {self.rev}")

        seq = int(self.rev.rsplit("-", 1)[-1]) + 1 if self.rev.startswith("rev-") else 2
        self.content = content
        self.rev = f"rev-{seq:03d}"
        return self._current_entry()


def test_compute_dropbox_content_hash_single_and_multi_block() -> None:
    empty = b""
    assert compute_dropbox_content_hash(empty) == (
        hashlib.sha256(hashlib.sha256(b"").digest()).hexdigest()
    )

    small = b"hello dropbox\n"
    assert compute_dropbox_content_hash(small) == (
        hashlib.sha256(hashlib.sha256(small).digest()).hexdigest()
    )

    # Multi-block (> 4 MiB) must hash each 4 MiB chunk separately, unlike plain SHA-256.
    two_blocks = (b"A" * DROPBOX_CONTENT_HASH_BLOCK_SIZE) + b"tail-block"
    expected_multi = hashlib.sha256(
        hashlib.sha256(b"A" * DROPBOX_CONTENT_HASH_BLOCK_SIZE).digest()
        + hashlib.sha256(b"tail-block").digest()
    ).hexdigest()
    assert compute_dropbox_content_hash(two_blocks) == expected_multi
    assert expected_multi != hashlib.sha256(two_blocks).hexdigest()


@pytest.mark.asyncio
async def test_successful_append_and_post_upload_verification() -> None:
    client = FakeReadWriteDropboxClient()
    original_bytes = client.content
    writer = MasterProfileWriter(client, profile_path=INTENDED_MASTER_PROFILE_PATH)
    event = _make_event(evidence_url="https://github.com/yossefbelal1/Hivebox/pull/6")

    result = await writer.append_progress_event(event)

    assert result.status == "appended"
    assert result.previous_rev == "rev-001"
    assert result.new_rev == "rev-002"
    assert result.file_id == "id:master-profile-001"
    assert result.attempts == 1
    assert result.content_hash == compute_dropbox_content_hash(client.content)
    assert client.content.startswith(original_bytes)
    assert build_event_marker(result.event_key).encode("utf-8") in client.content
    assert b"https://github.com/yossefbelal1/Hivebox/pull/6" in client.content
    assert client.upload_calls[0]["autorename"] is False
    assert client.upload_calls[0]["strict_conflict"] is True
    assert client.upload_calls[0]["rev"] == "rev-001"
    assert client.download_calls == 2


@pytest.mark.asyncio
async def test_duplicate_event_prevented_idempotently() -> None:
    client = FakeReadWriteDropboxClient()
    writer = MasterProfileWriter(client, profile_path=INTENDED_MASTER_PROFILE_PATH)
    event = _make_event()

    first = await writer.append_progress_event(event)
    assert first.status == "appended"
    content_after_first = client.content

    second = await writer.append_progress_event(event)
    assert second.status == "already_recorded"
    assert second.previous_rev == first.new_rev
    assert second.new_rev == first.new_rev
    assert client.content == content_after_first
    assert len(client.upload_calls) == 1


@pytest.mark.asyncio
async def test_revision_conflict_exhausts_retries() -> None:
    client = FakeReadWriteDropboxClient(always_conflict=True)
    writer = MasterProfileWriter(
        client,
        profile_path=INTENDED_MASTER_PROFILE_PATH,
        max_conflict_retries=3,
    )

    with pytest.raises(MasterProfileConflictError, match="Exceeded max_conflict_retries"):
        await writer.append_progress_event(_make_event())

    assert len(client.upload_calls) == 3
    assert client.download_calls == 3


@pytest.mark.asyncio
async def test_concurrent_modification_already_recorded_returns_idempotently() -> None:
    event = _make_event()
    marker = build_event_marker(build_event_key(event))
    concurrent_chunk = f"\n<!-- concurrent -->\n{marker}\n### Already written\n".encode()
    client = FakeReadWriteDropboxClient(concurrent_append_on_first_upload=concurrent_chunk)
    writer = MasterProfileWriter(
        client,
        profile_path=INTENDED_MASTER_PROFILE_PATH,
        max_conflict_retries=3,
    )

    result = await writer.append_progress_event(event)

    assert result.status == "already_recorded"
    assert result.new_rev == "rev-concurrent-002"
    assert result.attempts == 2
    assert len(client.upload_calls) == 1


@pytest.mark.asyncio
async def test_recovery_after_concurrent_unrelated_edit_conflict() -> None:
    concurrent_note = b"\n### Unrelated Concurrent Note\nDo not lose this line.\n"
    client = FakeReadWriteDropboxClient(concurrent_append_on_first_upload=concurrent_note)
    original_prefix = client.content
    writer = MasterProfileWriter(
        client,
        profile_path=INTENDED_MASTER_PROFILE_PATH,
        max_conflict_retries=3,
    )
    event = _make_event(item_id="m2-python-libs-recall", status="In Progress")

    result = await writer.append_progress_event(event)

    assert result.status == "appended"
    assert result.attempts == 2
    assert result.previous_rev == "rev-concurrent-002"
    assert client.upload_calls[0]["rev"] == "rev-001"
    assert client.upload_calls[1]["rev"] == "rev-concurrent-002"
    assert client.content.startswith(original_prefix + concurrent_note)
    assert build_event_marker(result.event_key).encode("utf-8") in client.content


@pytest.mark.asyncio
async def test_failed_upload_propagates_without_verification() -> None:
    client = FakeReadWriteDropboxClient(
        fail_upload_with=DropboxTransientError("Dropbox upload failed (503)")
    )
    writer = MasterProfileWriter(client, profile_path=INTENDED_MASTER_PROFILE_PATH)

    with pytest.raises(DropboxTransientError, match="503"):
        await writer.append_progress_event(_make_event())

    assert client.download_calls == 1


@pytest.mark.asyncio
async def test_failed_post_upload_verification_cases() -> None:
    event = _make_event()

    # Case 1: Post-download returns tampered bytes
    c1 = FakeReadWriteDropboxClient(corrupt_post_download_bytes=b"tampered payload")
    with pytest.raises(MasterProfileVerificationError, match="do not match uploaded"):
        await MasterProfileWriter(
            c1, profile_path=INTENDED_MASTER_PROFILE_PATH
        ).append_progress_event(event)

    # Case 2: Post-download metadata rev fails to advance / mismatches upload rev
    c2 = FakeReadWriteDropboxClient()
    c2.corrupt_post_download_entry = DropboxEntry(
        entry_type="file",
        name="Youssef-Kamel-DevOps-Master-Profile.md",
        path_lower="/documents/youssef-kamel-devops-master-profile.md",
        path_display=INTENDED_MASTER_PROFILE_PATH,
        file_id="id:master-profile-001",
        rev="rev-001",
        content_hash=None,
        size=10,
    )
    with pytest.raises(MasterProfileVerificationError, match="rev mismatch"):
        await MasterProfileWriter(
            c2, profile_path=INTENDED_MASTER_PROFILE_PATH
        ).append_progress_event(event)

    # Case 3: Post-download reports wrong file_id identity
    c3 = FakeReadWriteDropboxClient()

    async def _bad_identity_download(path: str) -> tuple[DropboxEntry, bytes]:
        if c3.download_calls == 0:
            c3.download_calls += 1
            return c3._current_entry(), c3.content
        c3.download_calls += 1
        bad = DropboxEntry(
            entry_type="file",
            name="Youssef-Kamel-DevOps-Master-Profile.md",
            path_lower=c3.path_display.lower(),
            path_display=c3.path_display,
            file_id="id:different-file-999",
            rev=c3.rev,
            content_hash=compute_dropbox_content_hash(c3.content),
            size=len(c3.content),
        )
        return bad, c3.content

    c3.download_file_with_metadata = _bad_identity_download  # type: ignore[method-assign]
    with pytest.raises(MasterProfileVerificationError, match="identity changed"):
        await MasterProfileWriter(
            c3, profile_path=INTENDED_MASTER_PROFILE_PATH
        ).append_progress_event(event)


def test_writer_requires_explicit_validated_master_profile_path() -> None:
    client = FakeReadWriteDropboxClient()

    # Must require explicit profile_path (no silent default)
    with pytest.raises(TypeError):
        MasterProfileWriter(client)  # type: ignore[call-arg]

    # Must reject accidental writes to arbitrary, placeholder, or progress-update markdown files
    for wrong_path in (
        "",
        "   ",
        "/Documents/other.md",
        "/Documents/Private-Learning-Profile.md",
        "/Documents/Progress Updates/2026-12-13-update.md",
        "/Documents/../Youssef-Kamel-DevOps-Master-Profile.md",
        "\\Documents\\Youssef-Kamel-DevOps-Master-Profile.md",
        "/Documents/Youssef-Kamel-DevOps-Master-Profile.txt",
    ):
        with pytest.raises(MasterProfilePathError):
            MasterProfileWriter(client, profile_path=wrong_path)

    # Rejects mismatch even when an explicit isolated test path is configured
    with pytest.raises(MasterProfilePathError):
        MasterProfileWriter(
            client,
            profile_path="/Documents/other-temp.md",
            expected_profile_path="/Documents/_isolated_temp_test.md",
        )

    # Accepts intended path (case-insensitive) and explicit matching isolated temp paths
    prod_writer = MasterProfileWriter(
        client, profile_path="/documents/youssef-kamel-devops-master-profile.md"
    )
    assert prod_writer.profile_path == "/documents/youssef-kamel-devops-master-profile.md"

    isolated_writer = MasterProfileWriter(
        FakeReadWriteDropboxClient(path_display="/Documents/_isolated_temp_test.md"),
        profile_path="/Documents/_isolated_temp_test.md",
        expected_profile_path="/Documents/_isolated_temp_test.md",
    )
    assert isolated_writer.profile_path == "/Documents/_isolated_temp_test.md"


@pytest.mark.asyncio
async def test_httpx_client_upload_and_download_with_metadata_and_409() -> None:
    seen_args: list[dict[str, object]] = []

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/2/files/download":
            body = b"# Existing\n"
            meta = {
                "name": "temp.md",
                "path_lower": "/documents/temp.md",
                "path_display": "/Documents/temp.md",
                "id": "id:tmp-1",
                "rev": "rev-1",
                "content_hash": compute_dropbox_content_hash(body),
                "size": len(body),
            }
            return httpx.Response(
                200,
                content=body,
                headers={"Dropbox-API-Result": json.dumps(meta)},
            )
        if request.url.path == "/2/files/upload":
            arg = json.loads(request.headers["Dropbox-API-Arg"])
            seen_args.append(arg)
            if arg["mode"]["update"] == "rev-stale":
                return httpx.Response(
                    409,
                    json={"error_summary": "path/conflict/file/", "error": {".tag": "path"}},
                )
            uploaded_meta = {
                "name": "temp.md",
                "path_lower": "/documents/temp.md",
                "path_display": "/Documents/temp.md",
                "id": "id:tmp-1",
                "rev": "rev-2",
                "content_hash": compute_dropbox_content_hash(request.content),
                "size": len(request.content),
            }
            return httpx.Response(200, json=uploaded_meta)
        return httpx.Response(404)

    async_client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    client = HttpxDropboxClient(access_token="sl.test-token", http_client=async_client)
    try:
        entry, content = await client.download_file_with_metadata("/Documents/temp.md")
        assert entry.rev == "rev-1"
        assert entry.file_id == "id:tmp-1"
        assert content == b"# Existing\n"

        updated = await client.upload_file(
            "/Documents/temp.md",
            b"# Existing\nnew\n",
            rev="rev-1",
            autorename=False,
            strict_conflict=True,
        )
        assert updated.rev == "rev-2"
        assert seen_args[0]["mode"] == {".tag": "update", "update": "rev-1"}
        assert seen_args[0]["autorename"] is False
        assert seen_args[0]["strict_conflict"] is True

        with pytest.raises(DropboxConflictError):
            await client.upload_file(
                "/Documents/temp.md",
                b"stale",
                rev="rev-stale",
                autorename=False,
                strict_conflict=True,
            )
    finally:
        await client.aclose()
        await async_client.aclose()
