"""Tests for baseline initialization, fail-closed sync, tamper detection, and rebaseline."""

from __future__ import annotations

import json

import pytest
from fastapi import FastAPI

from conftest import FakeDropboxClient, make_entry
from dropbox_sync.config import SyncSettings
from dropbox_sync.db import SyncStore
from dropbox_sync.integrity import (
    BaselineNotInitializedError,
    UnauthorizedRebaselineError,
    initialize_baseline,
    manual_rebaseline,
    process_entries,
)
from dropbox_sync.models import DropboxListFolderResult
from dropbox_sync.worker import SyncWorker


def _valid_md(item_id: str, summary: str, body: str = "Private reflection text.") -> bytes:
    return (
        "---\n"
        f"item_id: {item_id}\n"
        "status: Completed\n"
        "updated_at: 2026-12-12\n"
        f"summary: {summary}\n"
        "evidence_url: https://github.com/example-org/repo/pull/1\n"
        "confirm_completed: true\n"
        "---\n"
        f"\n{body}\n"
    ).encode()


async def test_idempotent_baseline_initialization_creates_no_incidents(
    test_settings: SyncSettings,
    sync_store: SyncStore,
    fake_client: FakeDropboxClient,
) -> None:
    p1 = "/Documents/Progress Updates/2026-12-01-m1.md"
    p2 = "/Documents/Progress Updates/2026-12-05-m2.md"
    fake_client.list_folder_responses.append(
        DropboxListFolderResult(
            entries=[
                make_entry("/Documents/Progress Updates", entry_type="folder"),
                make_entry(p1, file_id="id:1", rev="rev-1", content_hash="h-1"),
                make_entry(p2, file_id="id:2", rev="rev-2", content_hash="h-2"),
            ],
            cursor="cursor-baseline-1",
            has_more=False,
        )
    )

    first = await initialize_baseline(
        fake_client,
        sync_store,
        folder_prefix=test_settings.dropbox_folder_prefix,
    )
    assert first.initialized is True
    assert first.already_initialized is False
    assert first.files_recorded == 2
    assert first.cursor == "cursor-baseline-1"
    assert sync_store.is_baseline_initialized() is True
    assert sync_store.list_incidents() == []
    assert sync_store.list_processing_events() == []
    assert len(sync_store.list_tracked_files(status="active")) == 2

    # Second call must be a no-op and never call Dropbox again or create incidents.
    fake_client.calls.clear()
    second = await initialize_baseline(
        fake_client,
        sync_store,
        folder_prefix=test_settings.dropbox_folder_prefix,
    )
    assert second.initialized is False
    assert second.already_initialized is True
    assert second.files_recorded == 2
    assert second.cursor == "cursor-baseline-1"
    assert fake_client.calls == []
    assert sync_store.list_incidents() == []


async def test_fail_closed_when_sync_runs_before_baseline_initialized(
    test_settings: SyncSettings,
    sync_store: SyncStore,
    fake_client: FakeDropboxClient,
    sync_worker: SyncWorker,
) -> None:
    assert sync_store.is_baseline_initialized() is False

    new_entry = make_entry(
        "/Documents/Progress Updates/pre-baseline.md",
        file_id="id:pre",
        rev="rev-pre",
        content_hash="h-pre",
    )
    with pytest.raises(BaselineNotInitializedError):
        await process_entries(
            [new_entry],
            sync_store,
            fake_client,
            folder_prefix=test_settings.dropbox_folder_prefix,
            new_cursor="cursor-should-not-commit",
        )

    assert sync_store.get_cursor() is None
    assert sync_store.list_tracked_files() == []
    assert sync_store.list_processing_events() == []

    # Worker also fails closed without calling Dropbox API or updating cursor.
    job, _ = sync_store.enqueue_webhook_job("pre-base-job", ["dbid:1"], "sha-pre")
    ran = await sync_worker.run_once()
    assert ran is True
    assert fake_client.calls == []
    failed = sync_store.get_job(job.id)
    assert failed is not None
    assert failed.status == "failed"
    assert failed.last_error is not None and "Baseline" in failed.last_error
    assert sync_store.get_cursor() is None
    assert sync_store.list_tracked_files() == []


async def test_new_markdown_file_detection_creates_sanitized_event_and_tracks_file(
    test_settings: SyncSettings,
    sync_store: SyncStore,
    fake_client: FakeDropboxClient,
) -> None:
    fake_client.list_folder_responses.append(
        DropboxListFolderResult(entries=[], cursor="cursor-0", has_more=False)
    )
    await initialize_baseline(
        fake_client, sync_store, folder_prefix=test_settings.dropbox_folder_prefix
    )

    new_path = "/Documents/Progress Updates/2026-12-12-new.md"
    secret_body = "CONFIDENTIAL_BODY_DO_NOT_FORWARD"
    fake_client.set_file(
        new_path,
        _valid_md("m2-bash", "Completed module 2 bash debugging drills.", body=secret_body),
    )

    result = await process_entries(
        [make_entry(new_path, file_id="id:new-1", rev="rev-new-1", content_hash="h-new-1")],
        sync_store,
        fake_client,
        folder_prefix=test_settings.dropbox_folder_prefix,
        new_cursor="cursor-1",
    )

    assert result.incidents == []
    assert result.rejected_paths == []
    assert len(result.accepted_events) == 1
    ev = result.accepted_events[0]
    assert ev.item_id == "m2-bash"
    assert ev.status == "Completed"
    assert secret_body not in ev.model_dump_json()

    tracked = sync_store.get_tracked_file(new_path.lower())
    assert tracked is not None
    assert tracked.status == "active"
    assert tracked.rev == "rev-new-1"


async def test_historical_file_modification_quarantined_and_baseline_untouched(
    test_settings: SyncSettings,
    sync_store: SyncStore,
    fake_client: FakeDropboxClient,
) -> None:
    hist_path = "/Documents/Progress Updates/2026-12-01-hist.md"
    fake_client.list_folder_responses.append(
        DropboxListFolderResult(
            entries=[make_entry(hist_path, file_id="id:hist", rev="rev-1", content_hash="h-1")],
            cursor="cursor-0",
            has_more=False,
        )
    )
    await initialize_baseline(
        fake_client, sync_store, folder_prefix=test_settings.dropbox_folder_prefix
    )

    tampered_body = "TAMPERED_PRIVATE_BODY_SECRET"
    fake_client.set_file(
        hist_path,
        _valid_md("m1-hist", "Tampered summary attempt.", body=tampered_body),
    )
    fake_client.calls.clear()

    result = await process_entries(
        [make_entry(hist_path, file_id="id:hist", rev="rev-2", content_hash="h-2")],
        sync_store,
        fake_client,
        folder_prefix=test_settings.dropbox_folder_prefix,
        new_cursor="cursor-1",
    )

    assert result.accepted_events == []
    assert len(result.incidents) == 1
    inc = result.incidents[0]
    assert inc.incident_type == "historical_modified"
    assert inc.quarantined is True
    assert inc.expected_rev == "rev-1"
    assert inc.observed_rev == "rev-2"
    assert tampered_body not in inc.alert_payload_json

    alert = json.loads(inc.alert_payload_json)
    assert alert["alert_type"] == "dropbox_integrity_incident"
    assert alert["incident_type"] == "historical_modified"
    assert alert["quarantined"] is True
    assert alert["forwarding_blocked"] is True

    tracked = sync_store.get_tracked_file(hist_path.lower())
    assert tracked is not None
    assert tracked.status == "quarantined"
    # Baseline revision and content_hash remain untouched.
    assert tracked.rev == "rev-1"
    assert tracked.content_hash == "h-1"
    # Modified historical file was not downloaded or forwarded.
    assert not any(c[0] == "download_file" for c in fake_client.calls)


async def test_historical_file_deletion_triggers_incident_and_quarantine(
    test_settings: SyncSettings,
    sync_store: SyncStore,
    fake_client: FakeDropboxClient,
) -> None:
    hist_path = "/Documents/Progress Updates/2026-12-02-del.md"
    fake_client.list_folder_responses.append(
        DropboxListFolderResult(
            entries=[make_entry(hist_path, file_id="id:del", rev="rev-d1", content_hash="h-d1")],
            cursor="cursor-0",
            has_more=False,
        )
    )
    await initialize_baseline(
        fake_client, sync_store, folder_prefix=test_settings.dropbox_folder_prefix
    )

    result = await process_entries(
        [make_entry(hist_path, entry_type="deleted")],
        sync_store,
        fake_client,
        folder_prefix=test_settings.dropbox_folder_prefix,
        new_cursor="cursor-1",
    )

    assert result.accepted_events == []
    assert len(result.incidents) == 1
    inc = result.incidents[0]
    assert inc.incident_type == "historical_deleted"
    assert inc.quarantined is True
    assert inc.expected_rev == "rev-d1"

    alert = json.loads(inc.alert_payload_json)
    assert alert["incident_type"] == "historical_deleted"
    assert alert["forwarding_blocked"] is True

    tracked = sync_store.get_tracked_file(hist_path.lower())
    assert tracked is not None
    assert tracked.status == "quarantined"
    assert tracked.rev == "rev-d1"


async def test_historical_file_rename_triggers_incident_and_quarantines_both_paths(
    test_settings: SyncSettings,
    sync_store: SyncStore,
    fake_client: FakeDropboxClient,
) -> None:
    old_path = "/Documents/Progress Updates/2026-12-03-old.md"
    new_path = "/Documents/Progress Updates/2026-12-03-renamed.md"
    fake_client.list_folder_responses.append(
        DropboxListFolderResult(
            entries=[make_entry(old_path, file_id="id:move-1", rev="rev-m1", content_hash="h-m1")],
            cursor="cursor-0",
            has_more=False,
        )
    )
    await initialize_baseline(
        fake_client, sync_store, folder_prefix=test_settings.dropbox_folder_prefix
    )

    result = await process_entries(
        [
            make_entry(old_path, entry_type="deleted"),
            make_entry(new_path, file_id="id:move-1", rev="rev-m1", content_hash="h-m1"),
        ],
        sync_store,
        fake_client,
        folder_prefix=test_settings.dropbox_folder_prefix,
        new_cursor="cursor-1",
    )

    assert result.accepted_events == []
    assert len(result.incidents) == 1
    inc = result.incidents[0]
    assert inc.incident_type == "historical_renamed"
    assert inc.path_lower == old_path.lower()
    assert inc.related_path_lower == new_path.lower()
    assert inc.quarantined is True

    old_tracked = sync_store.get_tracked_file(old_path.lower())
    new_tracked = sync_store.get_tracked_file(new_path.lower())
    assert old_tracked is not None and old_tracked.status == "quarantined"
    assert new_tracked is not None and new_tracked.status == "quarantined"


async def test_replacement_attack_deleted_and_new_file_id_at_same_path(
    test_settings: SyncSettings,
    sync_store: SyncStore,
    fake_client: FakeDropboxClient,
) -> None:
    target_path = "/Documents/Progress Updates/2026-12-04-target.md"
    fake_client.list_folder_responses.append(
        DropboxListFolderResult(
            entries=[
                make_entry(target_path, file_id="id:orig-1", rev="rev-orig", content_hash="h-orig")
            ],
            cursor="cursor-0",
            has_more=False,
        )
    )
    await initialize_baseline(
        fake_client, sync_store, folder_prefix=test_settings.dropbox_folder_prefix
    )

    result = await process_entries(
        [
            make_entry(target_path, entry_type="deleted"),
            make_entry(target_path, file_id="id:attacker-2", rev="rev-new", content_hash="h-new"),
        ],
        sync_store,
        fake_client,
        folder_prefix=test_settings.dropbox_folder_prefix,
        new_cursor="cursor-1",
    )

    assert result.accepted_events == []
    assert len(result.incidents) == 1
    inc = result.incidents[0]
    assert inc.incident_type == "unexpected_baseline_mismatch"
    assert inc.quarantined is True
    assert inc.file_id == "id:attacker-2"

    tracked = sync_store.get_tracked_file(target_path.lower())
    assert tracked is not None
    assert tracked.status == "quarantined"
    assert tracked.file_id == "id:orig-1"
    assert tracked.rev == "rev-orig"


async def test_manual_rebaseline_authorization_audit_and_no_http_endpoint(
    test_settings: SyncSettings,
    sync_store: SyncStore,
    fake_client: FakeDropboxClient,
    webhook_app: FastAPI,
) -> None:
    # Verify NO /rebaseline HTTP route is exposed on the FastAPI app.
    route_paths = {getattr(route, "path", "") for route in webhook_app.routes}
    assert "/rebaseline" not in route_paths
    assert not any("rebaseline" in path.lower() for path in route_paths)

    old_path = "/Documents/Progress Updates/2026-12-01-old.md"
    fake_client.list_folder_responses.append(
        DropboxListFolderResult(
            entries=[make_entry(old_path, file_id="id:old", rev="rev-1", content_hash="h-1")],
            cursor="cursor-0",
            has_more=False,
        )
    )
    await initialize_baseline(
        fake_client, sync_store, folder_prefix=test_settings.dropbox_folder_prefix
    )

    # Missing or invalid secret must be rejected without touching tracked files or audit log.
    for bad_secret in ("", "wrong-rebaseline-secret"):
        with pytest.raises(UnauthorizedRebaselineError):
            await manual_rebaseline(
                fake_client,
                sync_store,
                provided_secret=bad_secret,
                expected_secret=test_settings.dropbox_rebaseline_secret,
                actor="operator-1",
                reason="Unauthorized attempt",
                folder_prefix=test_settings.dropbox_folder_prefix,
            )
    assert sync_store.list_rebaseline_audits() == []

    # Valid secret replaces tracked baseline and records rebaseline_audit.
    rebaselined_path = "/Documents/Progress Updates/2026-12-12-clean.md"
    fake_client.list_folder_responses.append(
        DropboxListFolderResult(
            entries=[
                make_entry(rebaselined_path, file_id="id:clean", rev="rev-c1", content_hash="h-c1")
            ],
            cursor="cursor-rebased-1",
            has_more=False,
        )
    )
    res = await manual_rebaseline(
        fake_client,
        sync_store,
        provided_secret=test_settings.dropbox_rebaseline_secret,
        expected_secret=test_settings.dropbox_rebaseline_secret,
        actor="sre-operator",
        reason="Approved baseline rotation after verified archive move",
        folder_prefix=test_settings.dropbox_folder_prefix,
    )

    assert res.files_rebaselined == 1
    assert res.cursor == "cursor-rebased-1"
    assert sync_store.get_cursor() == "cursor-rebased-1"
    assert sync_store.get_tracked_file(old_path.lower()) is None
    assert sync_store.get_tracked_file(rebaselined_path.lower()) is not None

    audits = sync_store.list_rebaseline_audits()
    assert len(audits) == 1
    assert audits[0]["actor"] == "sre-operator"
    assert audits[0]["previous_cursor"] == "cursor-0"
    assert audits[0]["new_cursor"] == "cursor-rebased-1"
    assert audits[0]["files_rebaselined"] == 1
