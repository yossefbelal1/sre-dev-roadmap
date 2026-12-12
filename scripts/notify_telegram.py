#!/usr/bin/env python3
"""Send sanitized GitHub Actions progress update notifications to Telegram.

Uses Python standard library only so it runs cleanly in GitHub Actions without
extra pip dependencies. Never logs or leaks TELEGRAM_BOT_TOKEN.
"""

from __future__ import annotations

import json
import os
import re
import sys
import urllib.error
import urllib.request
from typing import Any

TELEGRAM_MAX_TEXT = 4096

_SECRET_SCRUB_PATTERNS = (
    re.compile(r"\b\d{6,}:[A-Za-z0-9_-]{20,}\b"),
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),
    re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"\bsl\.[A-Za-z0-9._\-]{12,}"),
)


def scrub_notification_text(text: str, extra_secrets: tuple[str, ...] = ()) -> str:
    """Redact bot tokens or credential patterns before formatting or logging."""
    cleaned = text
    for secret in extra_secrets:
        if secret:
            cleaned = cleaned.replace(secret, "[REDACTED]")
    for pattern in _SECRET_SCRUB_PATTERNS:
        cleaned = pattern.sub("[REDACTED]", cleaned)
    return cleaned


def build_telegram_message(
    *,
    job_status: str,
    item_id: str,
    status: str,
    evidence_url: str,
    dry_run: bool,
    workflow_url: str,
    dashboard_url: str,
) -> str:
    """Format a concise, public-safe status notification for Telegram."""
    normalized_job = job_status.strip().lower()
    if normalized_job == "success":
        header = (
            "[DRY RUN OK] SRE Dev Progress Check"
            if dry_run
            else "[UPDATED] SRE Dev Roadmap Progress"
        )
    elif normalized_job == "cancelled":
        header = "[CANCELLED] SRE Dev Progress Workflow"
    else:
        header = "[FAILED] SRE Dev Progress Update"

    lines = [
        header,
        f"Item: {item_id.strip() or 'unknown'}",
        f"Target Status: {status.strip() or 'unknown'}",
        f"Mode: {'dry_run' if dry_run else 'live'}",
    ]
    if evidence_url.strip():
        lines.append(f"Evidence: {evidence_url.strip()}")
    if normalized_job == "success" and not dry_run and dashboard_url.strip():
        lines.append(f"Dashboard: {dashboard_url.strip()}")
    if workflow_url.strip():
        lines.append(f"Workflow Run: {workflow_url.strip()}")

    message = scrub_notification_text("\n".join(lines))
    return message[:TELEGRAM_MAX_TEXT]


def send_telegram_message(
    *,
    bot_token: str,
    chat_id: str,
    text: str,
    timeout_seconds: float = 15.0,
) -> dict[str, Any]:
    """Post a message to Telegram Bot API sendMessage."""
    url = f"https://api.telegram.org/bot{bot_token.strip()}/sendMessage"
    payload = json.dumps(
        {
            "chat_id": chat_id.strip(),
            "text": text[:TELEGRAM_MAX_TEXT],
            "disable_web_page_preview": True,
        },
        ensure_ascii=True,
    ).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout_seconds) as resp:
            raw_resp = resp.read().decode("utf-8", errors="replace")
            parsed = json.loads(raw_resp)
            if not isinstance(parsed, dict) or not parsed.get("ok"):
                raise RuntimeError("Telegram API returned non-ok response.")
            return parsed
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"Telegram API HTTP error: status={exc.code}") from None
    except urllib.error.URLError as exc:
        safe_reason = scrub_notification_text(str(exc.reason), (bot_token,))
        raise RuntimeError(f"Telegram API network error: {safe_reason}") from None


def main() -> int:
    bot_token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    if not bot_token or not chat_id:
        print("[TELEGRAM SKIPPED] TELEGRAM_BOT_TOKEN or TELEGRAM_CHAT_ID not configured.")
        return 0

    dry_run = os.environ.get("INPUT_DRY_RUN", "false").strip().lower() == "true"
    message = build_telegram_message(
        job_status=os.environ.get("JOB_STATUS", "failure"),
        item_id=os.environ.get("INPUT_ITEM_ID", ""),
        status=os.environ.get("INPUT_STATUS", ""),
        evidence_url=os.environ.get("INPUT_EVIDENCE_URL", ""),
        dry_run=dry_run,
        workflow_url=os.environ.get("WORKFLOW_URL", ""),
        dashboard_url=os.environ.get("DASHBOARD_URL", ""),
    )
    try:
        send_telegram_message(bot_token=bot_token, chat_id=chat_id, text=message)
    except RuntimeError as exc:
        safe_msg = scrub_notification_text(str(exc), (bot_token,))
        print(f"[TELEGRAM ERROR] {safe_msg}", file=sys.stderr)
        return 1

    print("[TELEGRAM OK] Workflow notification delivered.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
