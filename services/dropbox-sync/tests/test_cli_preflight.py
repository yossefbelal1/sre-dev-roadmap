"""Tests for read-only dropbox-sync preflight and baseline zero-outbox guarantees."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

import httpx

from conftest import FakeDropboxClient, make_entry
from dropbox_sync.cli import _run_command, build_parser, run_preflight
from dropbox_sync.config import SyncSettings
from dropbox_sync.db import SyncStore
from dropbox_sync.dropbox_client import HttpxDropboxClient
from dropbox_sync.models import DropboxListFolderResult


async def test_preflight_verifies_folder_without_mutating_baseline_or_outbox(
    test_settings: SyncSettings,
    sync_store: SyncStore,
    fake_client: FakeDropboxClient,
) -> None:
    md_path = "/Documents/Progress Updates/2026-12-01-history.md"
    secret_body = "PRIVATE_BODY_TEXT_MUST_NEVER_BE_RETURNED"
    fake_client.set_file(
        md_path,
        (
            "---\n"
            "item_id: module-01\n"
            "status: In Progress\n"
            "updated_at: 2026-12-01\n"
            "summary: Historical note.\n"
            "---\n"
            f"\n{secret_body}\n"
        ).encode(),
    )
    fake_client.list_folder_responses.append(
        DropboxListFolderResult(
            entries=[
                make_entry("/Documents/Progress Updates", entry_type="folder"),
                make_entry(md_path, file_id="id:h1", rev="rev-h1", content_hash="hash-h1"),
            ],
            cursor="cursor-page-1",
            has_more=False,
        )
    )

    report = await run_preflight(fake_client, sync_store, test_settings)

    assert report["command"] == "preflight"
    assert report["folder_prefix"] == "Documents/Progress Updates/"
    assert report["markdown_files_count"] == 1
    assert report["markdown_paths_preview"] == [md_path]
    assert report["baseline_initialized"] is False
    assert report["tracked_files_count"] == 0
    assert report["github_outbox_total"] == 0
    assert report["historical_will_dispatch_to_github"] == 0
    assert secret_body not in str(report)
    assert sync_store.is_baseline_initialized() is False
    assert sync_store.list_tracked_files() == []
    assert sync_store.list_outbox_items() == []


async def test_init_baseline_via_cli_records_history_with_zero_outbox_dispatch(
    test_settings: SyncSettings,
    sync_store: SyncStore,
    fake_client: FakeDropboxClient,
) -> None:
    p1 = "/Documents/Progress Updates/2026-12-02-old.md"
    fake_client.list_folder_responses.append(
        DropboxListFolderResult(
            entries=[make_entry(p1, file_id="id:old", rev="rev-old", content_hash="hash-old")],
            cursor="cursor-init-cli",
            has_more=False,
        )
    )

    parser = build_parser()
    args: argparse.Namespace = parser.parse_args(["init-baseline"])
    result = await _run_command(
        args,
        test_settings,
        store=sync_store,
        client=fake_client,
    )

    assert result == {
        "command": "init-baseline",
        "initialized": True,
        "already_initialized": False,
        "files_recorded": 1,
        "tracked_files_total": 1,
        "pending_outbox_rows": 0,
        "total_outbox_rows": 0,
    }
    assert sync_store.is_baseline_initialized() is True
    assert sync_store.list_outbox_items() == []


async def test_httpx_get_current_account_handles_verified_and_missing_scope(
    sync_store: SyncStore,
    test_settings: SyncSettings,
) -> None:
    calls: list[str] = []

    def _handler(request: httpx.Request) -> httpx.Response:
        calls.append(str(request.url))
        if len(calls) == 1:
            return httpx.Response(
                200,
                json={
                    "account_id": "dbid:AAH4f99T0taONIb-OurWxbNQ6ywGRopQngc",
                    "name": {"display_name": "Youssef Belal"},
                    "email_verified": True,
                },
            )
        if str(request.url).endswith("/2/users/get_current_account"):
            return httpx.Response(
                403,
                json={"error_summary": "missing_scope/account_info.read/..."},
            )
        return httpx.Response(200, json={"entries": [], "cursor": "c-empty", "has_more": False})

    async with httpx.AsyncClient(transport=httpx.MockTransport(_handler)) as http_client:
        dbx = HttpxDropboxClient("test-token", http_client=http_client)
        acct = await dbx.get_current_account()
        assert acct["account_id"].startswith("dbid:")
        assert acct["display_name"] == "Youssef Belal"

        preflight_args = build_parser().parse_args(["preflight"])
        res: dict[str, Any] = await _run_command(
            preflight_args,
            test_settings,
            store=sync_store,
            client=dbx,
        )
        assert res["account_scope_status"] == "missing_account_info_read_scope"
        assert res["markdown_files_count"] == 0
        assert res["historical_will_dispatch_to_github"] == 0


def test_load_env_file_defaults_handles_unquoted_spaces_without_shell(tmp_path: Path) -> None:
    from dropbox_sync.cli import _load_env_file_defaults

    env_file = tmp_path / "dropbox-sync.env"
    env_file.write_text(
        "# Comment line\n"
        "DROPBOX_FOLDER_PREFIX=Documents/Progress Updates/\n"
        "DROPBOX_APP_SECRET=sec$with$chars\n"
        'LOG_LEVEL="INFO"\n',
        encoding="utf-8",
    )
    loaded = _load_env_file_defaults(env_file)
    assert loaded["DROPBOX_FOLDER_PREFIX"] == "Documents/Progress Updates/"
    assert loaded["DROPBOX_APP_SECRET"] == "sec$with$chars"
    assert loaded["LOG_LEVEL"] == "INFO"
