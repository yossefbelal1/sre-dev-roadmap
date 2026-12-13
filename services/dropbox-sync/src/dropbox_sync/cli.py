"""Command-line interface for baseline initialization and authorized rebaseline."""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
from collections.abc import Sequence
from pathlib import Path

from dropbox_sync.config import SyncSettings
from dropbox_sync.db import SyncStore
from dropbox_sync.dropbox_client import DropboxClient, DropboxError, HttpxDropboxClient
from dropbox_sync.integrity import (
    UnauthorizedRebaselineError,
    initialize_baseline,
    manual_rebaseline,
)
from dropbox_sync.logging_utils import configure_logging, scrub_text
from dropbox_sync.models import DropboxEntry
from dropbox_sync.watchdog import TelegramNotifier, run_watchdog


def _load_env_file_defaults(env_file: Path) -> dict[str, str]:
    """Parse KEY=VALUE pairs safely without shell evaluation (handles spaces/symbols)."""
    if not env_file.is_file():
        raise ValueError(f"Environment file not found: {env_file}")
    merged = dict(os.environ)
    for raw_line in env_file.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        clean_key = key.strip()
        clean_val = value.strip()
        if len(clean_val) >= 2 and clean_val[0] == clean_val[-1] and clean_val[0] in {"'", '"'}:
            clean_val = clean_val[1:-1]
        if clean_key:
            merged[clean_key] = clean_val
    return merged


def build_parser() -> argparse.ArgumentParser:
    """Build the CLI argument parser for dropbox-sync."""
    parser = argparse.ArgumentParser(
        prog="dropbox-sync",
        description="CLI administration tool for Dropbox append-only baseline and rebaseline.",
    )
    parser.add_argument(
        "--env-file",
        type=Path,
        default=None,
        help="Optional EnvironmentFile loaded safely by Python without shell sourcing.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser(
        "preflight",
        help="Read-only verification of Dropbox account, target folder, and zero outbox mutation.",
    )

    subparsers.add_parser(
        "init-baseline",
        help="Idempotently initialize the append-only baseline from Dropbox.",
    )

    rebaseline_parser = subparsers.add_parser(
        "rebaseline",
        help="Explicitly authorize and record a manual rebaseline with audit log.",
    )
    rebaseline_parser.add_argument(
        "--actor",
        required=True,
        help="Operator identifier recorded in rebaseline_audit.",
    )
    rebaseline_parser.add_argument(
        "--reason",
        required=True,
        help="Audit justification recorded in rebaseline_audit.",
    )
    rebaseline_parser.add_argument(
        "--secret",
        required=True,
        help="Authorization secret verified against DROPBOX_REBASELINE_SECRET.",
    )

    watchdog_parser = subparsers.add_parser(
        "watchdog",
        help=(
            "Evaluate outbox/job/incident health, deduplicate alerts, "
            "and optionally notify Telegram."
        ),
    )
    watchdog_parser.add_argument(
        "--fail-on-degraded",
        action="store_true",
        help="Exit with code 1 when health status is degraded (for monitoring probes).",
    )
    watchdog_parser.add_argument(
        "--outbox-stuck-seconds",
        type=float,
        default=None,
        help="Override DROPBOX_SYNC_OUTBOX_STUCK_SECONDS threshold.",
    )
    watchdog_parser.add_argument(
        "--cooldown-seconds",
        type=float,
        default=None,
        help="Override DROPBOX_SYNC_WATCHDOG_COOLDOWN_SECONDS deduplication window.",
    )
    return parser


async def run_preflight(
    client: DropboxClient,
    store: SyncStore,
    settings: SyncSettings,
) -> dict[str, object]:
    """Verify Dropbox access and folder contents without mutating baseline or outbox."""
    account_info: dict[str, str] | None = None
    account_scope_status = "unavailable"
    account_getter = getattr(client, "get_current_account", None)
    if callable(account_getter):
        try:
            account_info = await account_getter()
            account_scope_status = "verified"
        except DropboxError as exc:
            if "missing_scope" in str(exc) or "missing required scope" in str(exc):
                account_scope_status = "missing_account_info_read_scope"
            else:
                raise

    page = await client.list_folder(
        settings.dropbox_api_folder_path,
        recursive=True,
        include_deleted=True,
    )
    entries: list[DropboxEntry] = list(page.entries)
    while page.has_more:
        page = await client.list_folder_continue(page.cursor)
        entries.extend(page.entries)

    norm_prefix = "/" + settings.dropbox_folder_prefix.lower()
    active_md_paths = [
        entry.path_display
        for entry in entries
        if entry.entry_type == "file"
        and entry.path_lower.startswith(norm_prefix)
        and entry.path_lower.endswith(".md")
    ]

    content_read_status = "not_tested_empty_folder"
    if active_md_paths:
        raw_sample = await client.download_file(active_md_paths[0])
        sample_len = len(raw_sample)
        del raw_sample
        content_read_status = f"verified_{sample_len}_bytes_discarded"

    return {
        "command": "preflight",
        "account_scope_status": account_scope_status,
        "oauth_refresh_enabled": settings.dropbox_oauth_refresh_enabled,
        "account_id": account_info.get("account_id", "") if account_info else "",
        "account_display_name": account_info.get("display_name", "") if account_info else "",
        "folder_prefix": settings.dropbox_folder_prefix,
        "dropbox_api_folder_path": settings.dropbox_api_folder_path,
        "total_entries_listed": len(entries),
        "markdown_files_count": len(active_md_paths),
        "markdown_paths_preview": active_md_paths[:20],
        "content_read_status": content_read_status,
        "baseline_initialized": store.is_baseline_initialized(),
        "tracked_files_count": len(store.list_tracked_files()),
        "github_outbox_total": len(store.list_outbox_items()),
        "github_dispatch_enabled": settings.github_dispatch_enabled,
        "master_profile_enabled": settings.master_profile_enabled,
        "master_profile_path": settings.dropbox_master_profile_path,
        "master_profile_outbox_total": len(store.list_master_profile_outbox_items()),
        "historical_will_dispatch_to_github": 0,
    }


async def _run_command(
    args: argparse.Namespace,
    settings: SyncSettings,
    *,
    store: SyncStore | None = None,
    client: DropboxClient | None = None,
    notifier: TelegramNotifier | None = None,
) -> dict[str, object]:
    owns_store = store is None
    owns_client = client is None and args.command != "watchdog"
    resolved_store = store or SyncStore(
        settings.db_path,
        folder_prefix=settings.dropbox_folder_prefix,
    )
    resolved_client: DropboxClient | None = client
    if resolved_client is None and args.command != "watchdog":
        resolved_client = HttpxDropboxClient(
            settings.dropbox_access_token,
            app_key=settings.dropbox_app_key,
            app_secret=settings.dropbox_app_secret,
            refresh_token=settings.dropbox_refresh_token,
        )
    try:
        if args.command == "watchdog":
            stuck_override = getattr(args, "outbox_stuck_seconds", None)
            cooldown_override = getattr(args, "cooldown_seconds", None)
            if stuck_override is not None and stuck_override <= 0:
                raise ValueError("--outbox-stuck-seconds must be greater than zero.")
            if cooldown_override is not None and cooldown_override < 0:
                raise ValueError("--cooldown-seconds must be greater than or equal to zero.")
            return await run_watchdog(
                resolved_store,
                settings,
                notifier=notifier,
                outbox_stuck_seconds=stuck_override,
                cooldown_seconds=cooldown_override,
            )

        assert resolved_client is not None
        if args.command == "preflight":
            return await run_preflight(resolved_client, resolved_store, settings)

        if args.command == "init-baseline":
            init_res = await initialize_baseline(
                resolved_client,
                resolved_store,
                folder_prefix=settings.dropbox_folder_prefix,
            )
            return {
                "command": "init-baseline",
                "initialized": init_res.initialized,
                "already_initialized": init_res.already_initialized,
                "files_recorded": init_res.files_recorded,
                "tracked_files_total": len(resolved_store.list_tracked_files()),
                "pending_outbox_rows": resolved_store.count_pending_outbox(),
                "total_outbox_rows": len(resolved_store.list_outbox_items()),
            }

        if args.command == "rebaseline":
            rebaseline_res = await manual_rebaseline(
                resolved_client,
                resolved_store,
                provided_secret=args.secret,
                expected_secret=settings.dropbox_rebaseline_secret,
                actor=args.actor,
                reason=args.reason,
                folder_prefix=settings.dropbox_folder_prefix,
            )
            return {
                "command": "rebaseline",
                "actor": rebaseline_res.actor,
                "reason": rebaseline_res.reason,
                "files_rebaselined": rebaseline_res.files_rebaselined,
            }

        raise ValueError(f"Unsupported command: {args.command!r}")
    finally:
        if owns_client and isinstance(resolved_client, HttpxDropboxClient):
            await resolved_client.aclose()
        if owns_store:
            resolved_store.close()


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entry point returning POSIX exit code."""
    parser = build_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)

    env_map: dict[str, str] | None = None
    try:
        if args.env_file is not None:
            env_map = _load_env_file_defaults(args.env_file)
        settings = SyncSettings.from_env(env_map)
        configure_logging(level=settings.log_level, secrets=settings.configured_secrets())
        result = asyncio.run(_run_command(args, settings))
    except (UnauthorizedRebaselineError, ValueError, DropboxError, OSError) as exc:
        secrets: tuple[str, ...] = ()
        try:
            secrets = SyncSettings.from_env(env_map).configured_secrets()
        except (ValueError, OSError):
            pass
        safe_msg = scrub_text(str(exc), extra_secrets=secrets)
        print(json.dumps({"error": safe_msg}, ensure_ascii=True), file=sys.stderr)
        return 1

    print(json.dumps(result, ensure_ascii=True))
    if (
        args.command == "watchdog"
        and getattr(args, "fail_on_degraded", False)
        and result.get("status") == "degraded"
    ):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
