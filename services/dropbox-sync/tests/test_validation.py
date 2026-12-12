"""Tests for strict Markdown frontmatter validation, path safety, and privacy/log scrubbing."""

from __future__ import annotations

import io
import json
import logging

import pytest

from conftest import FakeDropboxClient, make_entry
from dropbox_sync.config import SyncSettings
from dropbox_sync.db import SyncStore
from dropbox_sync.integrity import initialize_baseline, process_entries
from dropbox_sync.logging_utils import REDACTED, JsonLogFormatter, configure_logging, scrub_text
from dropbox_sync.models import DropboxListFolderResult, SanitizedProgressEvent
from dropbox_sync.validator import (
    ALLOWED_STATUSES,
    MarkdownValidationError,
    build_sanitized_progress_event,
    normalize_and_validate_markdown_path,
    validate_progress_markdown,
)


def test_valid_frontmatter_without_evidence_url_and_body_discarded() -> None:
    private_body = (
        "\n# Private Journal\n"
        "Discussed salary expectations ($120k) and family medical appointment.\n"
        "Email me at private-person@example.com.\n"
    )
    raw = (
        "---\n"
        "item_id: m2-linux-permissions\n"
        "status: In Progress\n"
        "updated_at: 2026-12-12\n"
        "summary: Practiced Linux permission drills and audited shell checklist.\n"
        "---\n" + private_body
    ).encode("utf-8")

    validated = validate_progress_markdown(
        "Documents/Progress Updates/2026-12-12-m2.md",
        raw,
    )
    assert validated.item_id == "m2-linux-permissions"
    assert validated.status == "In Progress"
    assert validated.updated_at == "2026-12-12"
    assert validated.evidence_url is None
    assert validated.confirm_completed is False
    assert validated.normalized_path_lower == "/documents/progress updates/2026-12-12-m2.md"

    event = build_sanitized_progress_event(
        validated,
        source_path="/Documents/Progress Updates/2026-12-12-m2.md",
        file_id="id:abc",
        rev="rev1",
        content_hash="hash1",
    )
    assert isinstance(event, SanitizedProgressEvent)
    serialized = event.model_dump_json()
    assert "Private Journal" not in serialized
    assert "salary" not in serialized
    assert "medical" not in serialized
    assert "private-person@example.com" not in serialized


@pytest.mark.parametrize("status_value", sorted(ALLOWED_STATUSES))
def test_all_allowed_statuses_accepted_without_external_evidence(status_value: str) -> None:
    raw = (
        "---\n"
        "item_id: item-1\n"
        f"status: {status_value}\n"
        'updated_at: "2026-12-12T10:30:00Z"\n'
        "summary: Routine user-confirmed learning progress update.\n"
        "---\n"
    ).encode()
    validated = validate_progress_markdown("Documents/Progress Updates/update.md", raw)
    assert validated.status == status_value
    assert validated.evidence_url is None
    assert validated.updated_at == "2026-12-12T10:30:00+00:00"
    if status_value == "Completed":
        assert validated.confirm_completed is True


def test_completed_learning_record_allows_optional_url_and_rejects_explicit_false_confirm() -> None:
    explicit_false = (
        b"---\n"
        b"item_id: interview-m1\n"
        b"status: Completed\n"
        b"updated_at: 2026-12-12\n"
        b"summary: Attempting completion while explicitly setting confirm_completed false.\n"
        b"confirm_completed: false\n"
        b"---\n"
    )
    with pytest.raises(MarkdownValidationError) as exc_cf:
        validate_progress_markdown("Documents/Progress Updates/no-confirm.md", explicit_false)
    assert exc_cf.value.error_code == "missing_confirm_completed"

    bad_bool = (
        b"---\n"
        b"item_id: module-02\n"
        b"status: In Progress\n"
        b"updated_at: 2026-12-12\n"
        b"summary: Invalid confirm_completed string must fail.\n"
        b'confirm_completed: "true"\n'
        b"---\n"
    )
    with pytest.raises(MarkdownValidationError) as exc_bool:
        validate_progress_markdown("Documents/Progress Updates/bad-bool.md", bad_bool)
    assert exc_bool.value.error_code == "invalid_confirm_completed"

    learning_completed_no_url = (
        b"---\n"
        b"item_id: interview-m1\n"
        b"status: Completed\n"
        b"updated_at: 2026-12-12\n"
        b"summary: Completed Module 1 interview questions review in study session.\n"
        b'evidence_url: ""\n'
        b"---\n"
    )
    validated_edu = validate_progress_markdown(
        "Documents/Progress Updates/edu-ok.md",
        learning_completed_no_url,
    )
    assert validated_edu.status == "Completed"
    assert validated_edu.confirm_completed is True
    assert validated_edu.evidence_url is None

    valid_with_optional_url = (
        b"---\n"
        b"item_id: hivebox-phase-1\n"
        b"status: Completed\n"
        b"updated_at: 2026-12-12\n"
        b"summary: Completed HiveBox Phase 1 repository setup.\n"
        b"evidence_url: https://github.com/yossefbelal1/Hivebox\n"
        b"confirm_completed: true\n"
        b"---\n"
    )
    validated = validate_progress_markdown(
        "Documents/Progress Updates/ok.md", valid_with_optional_url
    )
    assert validated.status == "Completed"
    assert validated.confirm_completed is True
    assert validated.evidence_url == "https://github.com/yossefbelal1/Hivebox"


def test_optional_public_https_evidence_url_validated() -> None:
    raw = (
        b"---\n"
        b"item_id: item-2\n"
        b"status: In Progress\n"
        b"updated_at: 2026-12-12\n"
        b"summary: Added container security lab documentation.\n"
        b"evidence_url: https://github.com/example-org/repo/pull/42\n"
        b"---\n"
    )
    validated = validate_progress_markdown("Documents/Progress Updates/item-2.md", raw)
    assert validated.evidence_url == "https://github.com/example-org/repo/pull/42"

    for bad_url in (
        "http://github.com/example-org/repo",
        "https://localhost/secret",
        "https://127.0.0.1/internal",
        "https://10.0.0.5/internal",
    ):
        bad_raw = (
            "---\n"
            "item_id: item-2\n"
            "status: In Progress\n"
            "updated_at: 2026-12-12\n"
            "summary: Added container security lab documentation.\n"
            f"evidence_url: {bad_url}\n"
            "---\n"
        ).encode()
        with pytest.raises(MarkdownValidationError) as exc_info:
            validate_progress_markdown("Documents/Progress Updates/item-2.md", bad_raw)
        assert exc_info.value.error_code == "invalid_url"


def test_rejects_invalid_status() -> None:
    raw = (
        b"---\n"
        b"item_id: m2-linux\n"
        b"status: Archived\n"
        b"updated_at: 2026-12-12\n"
        b"summary: Attempted invalid status value.\n"
        b"---\n"
    )
    with pytest.raises(MarkdownValidationError) as exc_info:
        validate_progress_markdown("Documents/Progress Updates/bad-status.md", raw)
    assert exc_info.value.error_code == "invalid_status"


@pytest.mark.parametrize("missing_field", ["item_id", "status", "updated_at", "summary"])
def test_rejects_missing_required_fields(missing_field: str) -> None:
    fields = {
        "item_id": "m2-linux",
        "status": "In Progress",
        "updated_at": "2026-12-12",
        "summary": "Valid summary line.",
    }
    del fields[missing_field]
    yaml_lines = "\n".join(f"{k}: {v}" for k, v in fields.items())
    raw = f"---\n{yaml_lines}\n---\n".encode()

    with pytest.raises(MarkdownValidationError) as exc_info:
        validate_progress_markdown("Documents/Progress Updates/missing.md", raw)
    assert exc_info.value.error_code == "missing_fields"


def test_rejects_duplicate_yaml_keys() -> None:
    raw = (
        b"---\n"
        b"item_id: m2-linux\n"
        b"status: Completed\n"
        b"status: Blocked\n"
        b"updated_at: 2026-12-12\n"
        b"summary: Duplicate key test.\n"
        b"---\n"
    )
    with pytest.raises(MarkdownValidationError) as exc_info:
        validate_progress_markdown("Documents/Progress Updates/dup.md", raw)
    assert exc_info.value.error_code == "duplicate_yaml_key"


def test_rejects_unknown_frontmatter_fields() -> None:
    raw = (
        b"---\n"
        b"item_id: m2-linux\n"
        b"status: Completed\n"
        b"updated_at: 2026-12-12\n"
        b"summary: Unknown field test.\n"
        b"extra_field: unexpected\n"
        b"---\n"
    )
    with pytest.raises(MarkdownValidationError) as exc_info:
        validate_progress_markdown("Documents/Progress Updates/unknown.md", raw)
    assert exc_info.value.error_code == "unknown_fields"


@pytest.mark.parametrize(
    ("bad_path", "expected_code"),
    [
        ("Documents/Progress Updates/../secret.md", "path_traversal"),
        ("Documents/Progress Updates/sub/../file.md", "path_traversal"),
        ("Documents/Progress Updates/file\x00.md", "invalid_path"),
        ("Documents\\Progress Updates\\file.md", "invalid_path"),
        ("Documents/Progress Updates/file\n.md", "invalid_path"),
        ("Documents/Private Notes/diary.md", "outside_approved_prefix"),
        ("Other/Progress Updates/note.md", "outside_approved_prefix"),
        ("Documents/Progress Updates/note.txt", "invalid_extension"),
        ("Documents/Progress Updates/.md", "invalid_extension"),
    ],
)
def test_rejects_path_traversal_null_bytes_outside_prefix_and_non_md(
    bad_path: str,
    expected_code: str,
) -> None:
    with pytest.raises(MarkdownValidationError) as exc_info:
        normalize_and_validate_markdown_path(bad_path)
    assert exc_info.value.error_code == expected_code


def test_rejects_oversized_markdown_document() -> None:
    raw = (
        "---\n"
        "item_id: m2-linux\n"
        "status: In Progress\n"
        "updated_at: 2026-12-12\n"
        "summary: Oversized body test.\n"
        "---\n" + ("x" * 3000)
    ).encode("utf-8")
    with pytest.raises(MarkdownValidationError) as exc_info:
        validate_progress_markdown(
            "Documents/Progress Updates/large.md",
            raw,
            max_bytes=2048,
        )
    assert exc_info.value.error_code == "payload_too_large"


@pytest.mark.parametrize(
    "updated_at_yaml",
    [
        "true",
        "false",
        "20261212",
        "123.45",
        '"2026-12-12T10:00:00"',
        '"2026-02-30"',
        '"not-a-date"',
    ],
)
def test_strict_date_type_rejects_coerced_bool_int_and_naive_dates(
    updated_at_yaml: str,
) -> None:
    raw = (
        "---\n"
        "item_id: m2-linux\n"
        "status: In Progress\n"
        f"updated_at: {updated_at_yaml}\n"
        "summary: Strict date validation test.\n"
        "---\n"
    ).encode()
    with pytest.raises(MarkdownValidationError) as exc_info:
        validate_progress_markdown("Documents/Progress Updates/bad-date.md", raw)
    assert exc_info.value.error_code == "invalid_updated_at"


def test_rejects_secrets_and_pii_inside_summary() -> None:
    fake_ghp = "ghp_" + "A" * 24
    fake_sk = "sk-" + "B" * 24
    fake_dropbox = "sl." + "C" * 16
    for secret in (fake_ghp, fake_sk, fake_dropbox, "user@private-mail.org", "my salary note"):
        raw = (
            "---\n"
            "item_id: m2-linux\n"
            "status: In Progress\n"
            "updated_at: 2026-12-12\n"
            f'summary: "Updated progress with {secret}"\n'
            "---\n"
        ).encode()
        with pytest.raises(MarkdownValidationError) as exc_info:
            validate_progress_markdown("Documents/Progress Updates/leak.md", raw)
        assert exc_info.value.error_code == "sensitive_summary"


async def test_private_body_and_secrets_never_exposed_in_db_or_structured_logs(
    test_settings: SyncSettings,
    sync_store: SyncStore,
    fake_client: FakeDropboxClient,
) -> None:
    fake_client.list_folder_responses.append(
        DropboxListFolderResult(
            entries=[],
            cursor="cursor-base",
            has_more=False,
        )
    )
    await initialize_baseline(
        fake_client,
        sync_store,
        folder_prefix=test_settings.dropbox_folder_prefix,
    )

    secret_marker = "PRIVATE_DIARY_SECRET_BODY_9911"
    fake_token = "sl." + "Z" * 18
    md_path = "/Documents/Progress Updates/2026-12-12-new.md"
    fake_client.set_file(
        md_path,
        (
            "---\n"
            "item_id: m2-shell\n"
            "status: Completed\n"
            "updated_at: 2026-12-12\n"
            "summary: Completed shell scripting lab.\n"
            "evidence_url: https://github.com/example-org/repo/pull/1\n"
            "confirm_completed: true\n"
            "---\n"
            f"\n{secret_marker}\nToken: {fake_token}\n"
        ).encode(),
    )

    stream = io.StringIO()
    logger = configure_logging(
        level="INFO",
        secrets=test_settings.configured_secrets(),
        logger_name="dropbox_sync",
    )
    handler = logging.StreamHandler(stream)
    handler.setFormatter(JsonLogFormatter(extra_secrets=test_settings.configured_secrets()))
    logger.addHandler(handler)
    try:
        new_entry = make_entry(md_path, file_id="id:new-1", rev="rev-1", content_hash="hash-1")
        result = await process_entries(
            [new_entry],
            sync_store,
            fake_client,
            folder_prefix=test_settings.dropbox_folder_prefix,
            new_cursor="cursor-2",
        )
        assert len(result.accepted_events) == 1

        # Trigger tamper incident on the same file.
        tampered_entry = make_entry(md_path, file_id="id:new-1", rev="rev-2", content_hash="hash-2")
        tamper_res = await process_entries(
            [tampered_entry],
            sync_store,
            fake_client,
            folder_prefix=test_settings.dropbox_folder_prefix,
            new_cursor="cursor-3",
        )
        assert len(tamper_res.incidents) == 1

        # Explicitly log sensitive-key extras and secrets to verify scrubber.
        logger.warning(
            "Diagnostic token=%s",
            test_settings.dropbox_access_token,
            extra={
                "authorization": f"Bearer {fake_token}",
                "markdown_body": secret_marker,
                "x_dropbox_signature": "deadbeef" * 8,
                "app_secret": test_settings.dropbox_app_secret,
            },
        )
    finally:
        logger.removeHandler(handler)

    for ev in sync_store.list_processing_events():
        dumped = ev.model_dump_json()
        assert secret_marker not in dumped
        assert fake_token not in dumped

    for inc in sync_store.list_incidents():
        dumped = inc.model_dump_json()
        assert secret_marker not in dumped
        assert fake_token not in dumped

    log_output = stream.getvalue()
    assert secret_marker not in log_output
    assert fake_token not in log_output
    assert test_settings.dropbox_access_token not in log_output
    assert test_settings.dropbox_app_secret not in log_output
    assert REDACTED in log_output

    last_log = json.loads(log_output.strip().splitlines()[-1])
    assert last_log["context"]["markdown_body"] == REDACTED
    assert last_log["context"]["authorization"] == REDACTED
    assert last_log["context"]["x_dropbox_signature"] == REDACTED

    scrubbed = scrub_text(
        f"Authorization: Bearer {fake_token} secret={test_settings.dropbox_app_secret}",
        extra_secrets=test_settings.configured_secrets(),
    )
    assert fake_token not in scrubbed
    assert test_settings.dropbox_app_secret not in scrubbed
