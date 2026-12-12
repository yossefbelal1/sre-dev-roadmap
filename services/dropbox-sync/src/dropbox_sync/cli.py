"""Command-line interface for baseline initialization and authorized rebaseline."""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
from collections.abc import Sequence

from dropbox_sync.config import SyncSettings
from dropbox_sync.db import SyncStore
from dropbox_sync.dropbox_client import DropboxError, HttpxDropboxClient
from dropbox_sync.integrity import (
    UnauthorizedRebaselineError,
    initialize_baseline,
    manual_rebaseline,
)
from dropbox_sync.logging_utils import configure_logging, scrub_text


def build_parser() -> argparse.ArgumentParser:
    """Build the CLI argument parser for dropbox-sync."""
    parser = argparse.ArgumentParser(
        prog="dropbox-sync",
        description="CLI administration tool for Dropbox append-only baseline and rebaseline.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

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
    return parser


async def _run_command(args: argparse.Namespace, settings: SyncSettings) -> dict[str, object]:
    store = SyncStore(settings.db_path, folder_prefix=settings.dropbox_folder_prefix)
    client = HttpxDropboxClient(settings.dropbox_access_token)
    try:
        if args.command == "init-baseline":
            init_res = await initialize_baseline(
                client,
                store,
                folder_prefix=settings.dropbox_folder_prefix,
            )
            return {
                "command": "init-baseline",
                "initialized": init_res.initialized,
                "already_initialized": init_res.already_initialized,
                "files_recorded": init_res.files_recorded,
            }

        if args.command == "rebaseline":
            rebaseline_res = await manual_rebaseline(
                client,
                store,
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
        await client.aclose()
        store.close()


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entry point returning POSIX exit code."""
    parser = build_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)

    try:
        settings = SyncSettings.from_env()
        configure_logging(level=settings.log_level, secrets=settings.configured_secrets())
        result = asyncio.run(_run_command(args, settings))
    except (UnauthorizedRebaselineError, ValueError, DropboxError) as exc:
        secrets: tuple[str, ...] = ()
        try:
            secrets = SyncSettings.from_env().configured_secrets()
        except ValueError:
            pass
        safe_msg = scrub_text(str(exc), extra_secrets=secrets)
        print(json.dumps({"error": safe_msg}, ensure_ascii=True), file=sys.stderr)
        return 1

    print(json.dumps(result, ensure_ascii=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
