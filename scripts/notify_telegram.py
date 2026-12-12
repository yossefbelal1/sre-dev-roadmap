#!/usr/bin/env python3
"""Send sanitized GitHub Actions notifications to Telegram.

Uses Python standard library only so it runs cleanly in GitHub Actions without
extra pip dependencies. Keeps educational progress dashboard updates strictly
separated from operational failure/cancellation alerts, escapes all dynamic
content for Telegram HTML mode, and never leaks secrets.
"""

from __future__ import annotations

import html
import json
import math
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

TELEGRAM_MAX_TEXT = 4096
DEFAULT_PROGRESS_PATH = Path(__file__).resolve().parent.parent / "static" / "data" / "progress.json"

STATUS_WEIGHT: dict[str, float] = {
    "Completed": 1.0,
    "Needs Review": 0.5,
    "In Progress": 0.25,
    "Blocked": 0.15,
    "Not Started": 0.0,
}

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


def _esc(value: object) -> str:
    """Scrub secret patterns and escape text safely for Telegram HTML parse_mode."""
    return html.escape(scrub_notification_text(str(value)), quote=True)


def _js_math_round(value: float) -> int:
    """Match JavaScript Math.round() behavior used by the Dashboard TypeScript metrics."""
    return int(math.floor(value + 0.5))


def summarize_group(
    items: list[dict[str, Any]],
    custom_weights: dict[str, float] | None = None,
) -> dict[str, int]:
    """Mirror src/data/progressMetrics.ts summarizeGroup calculations exactly."""
    total = len(items)
    if total == 0:
        return {
            "total": 0,
            "completed": 0,
            "in_progress": 0,
            "needs_review": 0,
            "blocked": 0,
            "not_started": 0,
            "strict_pct": 0,
            "weighted_pct": 0,
        }

    completed = sum(1 for it in items if it.get("status") == "Completed")
    in_progress = sum(1 for it in items if it.get("status") == "In Progress")
    needs_review = sum(1 for it in items if it.get("status") == "Needs Review")
    blocked = sum(1 for it in items if it.get("status") == "Blocked")
    not_started = sum(1 for it in items if it.get("status") == "Not Started")

    weight_sum = 0.0
    for item in items:
        item_id = str(item.get("id", ""))
        if custom_weights and item_id in custom_weights:
            weight_sum += custom_weights[item_id]
        else:
            weight_sum += STATUS_WEIGHT.get(str(item.get("status", "")), 0.0)

    return {
        "total": total,
        "completed": completed,
        "in_progress": in_progress,
        "needs_review": needs_review,
        "blocked": blocked,
        "not_started": not_started,
        "strict_pct": _js_math_round((completed / total) * 100),
        "weighted_pct": _js_math_round((weight_sum / total) * 100),
    }


def load_progress_snapshot(progress_path: Path | None) -> dict[str, Any] | None:
    """Load sanitized static/data/progress.json safely; return None if unavailable/invalid."""
    if progress_path is None or not progress_path.is_file():
        return None
    try:
        data = json.loads(progress_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    if not isinstance(data, dict) or not isinstance(data.get("items"), list):
        return None
    return data


def _find_current_module(
    modules: list[dict[str, Any]],
    target_item_id: str,
) -> dict[str, Any] | None:
    if target_item_id.startswith("module-"):
        for mod in modules:
            if mod.get("id") == target_item_id:
                return mod
    if target_item_id.startswith("m2-"):
        for mod in modules:
            if mod.get("id") == "module-02":
                return mod
    for preferred_status in ("In Progress", "Needs Review", "Not Started", "Completed"):
        for mod in modules:
            if mod.get("status") == preferred_status:
                return mod
    return modules[0] if modules else None


def _short_module_label(mod: dict[str, Any]) -> str:
    mod_id = str(mod.get("id", ""))
    m = re.match(r"^module-0?(\d+)$", mod_id)
    prefix = f"M{m.group(1)}" if m else mod_id
    return f"{prefix}: {mod.get('status', 'Unknown')}"


def _latest_confirmed_achievement(data: dict[str, Any]) -> str:
    items_by_id = {
        str(it.get("id", "")): it
        for it in data.get("items", [])
        if isinstance(it, dict)
    }
    history = [h for h in data.get("history", []) if isinstance(h, dict)]

    # Prefer latest history entry confirming Completed status
    for entry in reversed(history):
        if entry.get("new_status") == "Completed":
            item_id = str(entry.get("item_id", ""))
            title = str(items_by_id.get(item_id, {}).get("title") or item_id)
            ts = str(entry.get("timestamp", ""))[:10]
            return f"{title} ({ts})" if ts else title

    # Fallback: completed item with completion_date
    completed_items = [
        it
        for it in items_by_id.values()
        if it.get("status") == "Completed"
    ]
    if completed_items:
        completed_items.sort(
            key=lambda it: str(it.get("completion_date") or it.get("last_updated") or ""),
            reverse=True,
        )
        top = completed_items[0]
        dt = str(top.get("completion_date") or top.get("last_updated") or "")
        title = str(top.get("title") or top.get("id") or "Completed item")
        return f"{title} ({dt})" if dt else title

    if history:
        last = history[-1]
        item_id = str(last.get("item_id", ""))
        title = str(items_by_id.get(item_id, {}).get("title") or item_id)
        return f"{title} -> {last.get('new_status', 'Updated')}"

    return "No confirmed achievements recorded yet."


def _next_recommended_step(
    items: list[dict[str, Any]],
    current_module: dict[str, Any] | None,
) -> str:
    # Priority 1: Active In Progress topic/lab/hivebox items
    for it in items:
        if it.get("category") in {"topic", "lab", "hivebox"} and it.get("status") == "In Progress":
            return f"{it.get('title')} ({it.get('status')})"

    # Priority 2: Items awaiting verification/review
    for it in items:
        if it.get("category") in {"topic", "lab", "hivebox"} and it.get("status") == "Needs Review":
            return f"{it.get('title')} ({it.get('status')})"

    # Priority 3: Next gated milestone from DashboardMetrics unblockedNextUp order
    for gate_id in ("m2-quiz-interview", "gate-r0", "hivebox-phase-3", "module-03"):
        for it in items:
            if it.get("id") == gate_id and it.get("status") != "Completed":
                return f"{it.get('title')} ({it.get('status')})"

    if current_module is not None:
        return f"{current_module.get('title')} ({current_module.get('status')})"

    return "Check the SRE Dev Dashboard Next Actions tab."


def build_progress_dashboard_message(
    *,
    item_id: str,
    status: str,
    evidence_url: str,
    dry_run: bool,
    workflow_url: str,
    dashboard_url: str,
    progress_data: dict[str, Any] | None,
) -> str:
    """Format compact Telegram HTML Learning Progress Dashboard from verified progress data."""
    header_prefix = "[DRY RUN] " if dry_run else ""
    lines: list[str] = [
        f"<b>{header_prefix}SRE Dev Progress Update</b>",
    ]
    if dry_run:
        lines.append(
            f"<i>Preview only (progress.json untouched) | Target: {_esc(item_id or 'unknown')} -&gt; {_esc(status or 'unknown')}</i>"
        )

    if progress_data is None:
        lines.extend(
            [
                "",
                "<b>Roadmap Location:</b> Data unavailable",
                f"<b>Requested Change:</b> <code>{_esc(item_id or 'unknown')}</code> -&gt; <b>{_esc(status or 'unknown')}</b>",
                "",
                "<i>Progress ledger (static/data/progress.json) could not be loaded; percentages are omitted rather than guessed.</i>",
            ]
        )
    else:
        items = [it for it in progress_data.get("items", []) if isinstance(it, dict)]
        exp = progress_data.get("experience_summary") or {}
        if not isinstance(exp, dict):
            exp = {}

        modules = [it for it in items if it.get("category") == "module"]
        m2_subitems = [
            it
            for it in items
            if it.get("category") in {"topic", "lab"} and str(it.get("id", "")).startswith("m2-")
        ]
        m2_summary = summarize_group(m2_subitems)
        core_summary = summarize_group(
            modules,
            custom_weights={"module-02": m2_summary["weighted_pct"] / 100.0},
        )
        overall_summary = summarize_group(items)
        learning_items = [it for it in items if it.get("experience_scope") == "learning"]
        learning_summary = summarize_group(learning_items)

        target_item = next((it for it in items if it.get("id") == item_id.strip()), None)
        current_mod = _find_current_module(modules, item_id.strip())
        if current_mod is not None and current_mod.get("id") == "module-02" and m2_subitems:
            current_mod_summary = m2_summary
            current_mod_label = str(current_mod.get("title") or "Module 2")
        elif current_mod is not None:
            current_mod_summary = summarize_group([current_mod])
            current_mod_label = str(current_mod.get("title") or current_mod.get("id"))
        else:
            current_mod_summary = None
            current_mod_label = "Unavailable"

        stage_label = str(exp.get("learning_stage") or "Unavailable")
        section_label = (
            str(target_item.get("track"))
            if target_item and target_item.get("track")
            else stage_label
        )
        topic_label = (
            str(target_item.get("title"))
            if target_item and target_item.get("title")
            else (item_id.strip() or "Unavailable")
        )
        location_line = (
            f"{_esc(current_mod_label)} -&gt; {_esc(section_label)} -&gt; {_esc(topic_label)}"
        )

        # Progress percentages section
        stage_pct_line = (
            f"• Current Learning Stage ({_esc(stage_label)}): "
            f"<b>{learning_summary['weighted_pct']}%</b> coverage "
            f"(<b>{learning_summary['strict_pct']}%</b> verified)"
        )
        if current_mod_summary is not None:
            mod_pct_line = (
                f"• Current Module ({_esc(current_mod_label)}): "
                f"<b>{current_mod_summary['weighted_pct']}%</b> coverage "
                f"(<b>{current_mod_summary['strict_pct']}%</b> verified, "
                f"{current_mod_summary['completed']}/{current_mod_summary['total']} closed)"
            )
        else:
            mod_pct_line = "• Current Module: Data unavailable"

        roadmap_pct_line = (
            f"• Dynamic DevOps Roadmap (M1-M7): "
            f"<b>{core_summary['weighted_pct']}%</b> coverage "
            f"(<b>{core_summary['strict_pct']}%</b> verified, "
            f"{core_summary['completed']}/{core_summary['total']} closed) | "
            f"All {overall_summary['total']} items: <b>{overall_summary['weighted_pct']}%</b> coverage "
            f"(<b>{overall_summary['strict_pct']}%</b> verified)"
        )

        mod_lines = [f"• {_esc(_short_module_label(m))}" for m in modules] or [
            "• Module statuses unavailable"
        ]
        latest_achievement = _latest_confirmed_achievement(progress_data)
        next_step = _next_recommended_step(items, current_mod)

        lines.extend(
            [
                "",
                f"<b>Location:</b> {location_line}",
                "",
                "<b>Progress Estimates:</b>",
                stage_pct_line,
                mod_pct_line,
                roadmap_pct_line,
                "",
                "<b>Main Modules:</b>",
                *mod_lines,
                "",
                f"<b>Latest Confirmed Achievement:</b> {_esc(latest_achievement)}",
                f"<b>Next Recommended Step:</b> {_esc(next_step)}",
                "",
                "<i>Note: Percentages are estimates based on documented learning and practical achievements, not video completion alone.</i>",
            ]
        )

    link_parts: list[str] = []
    if dashboard_url.strip():
        link_parts.append(f'<a href="{_esc(dashboard_url.strip())}">SRE Dev Dashboard</a>')
    if evidence_url.strip():
        link_parts.append(f'<a href="{_esc(evidence_url.strip())}">Evidence</a>')
    if workflow_url.strip():
        link_parts.append(f'<a href="{_esc(workflow_url.strip())}">Workflow Run</a>')
    if link_parts:
        lines.append("")
        lines.append(" | ".join(link_parts))

    return "\n".join(lines)[:TELEGRAM_MAX_TEXT]


def build_operational_alert_message(
    *,
    job_status: str,
    item_id: str,
    status: str,
    dry_run: bool,
    workflow_url: str,
) -> str:
    """Format an operational error/cancellation alert separate from educational updates."""
    normalized = job_status.strip().lower()
    if normalized == "cancelled":
        title = "[OPERATIONAL ALERT] SRE Dev Progress Workflow Cancelled"
    else:
        title = "[OPERATIONAL ALERT] SRE Dev Progress Workflow Failed"

    lines = [
        f"<b>{_esc(title)}</b>",
        f"<b>Requested Item:</b> <code>{_esc(item_id.strip() or 'unknown')}</code> -&gt; {_esc(status.strip() or 'unknown')}",
        f"<b>Mode:</b> {'dry_run' if dry_run else 'live'}",
        f"<b>Job Status:</b> {_esc(job_status.strip() or 'failure')}",
        "",
        "<i>Progress ledger was not deployed by this failed/cancelled run. Inspect the workflow logs below.</i>",
    ]
    if workflow_url.strip():
        lines.append(f'<a href="{_esc(workflow_url.strip())}">Inspect Workflow Run</a>')
    return "\n".join(lines)[:TELEGRAM_MAX_TEXT]


def build_telegram_message(
    *,
    job_status: str,
    item_id: str,
    status: str,
    evidence_url: str,
    dry_run: bool,
    workflow_url: str,
    dashboard_url: str,
    progress_data: dict[str, Any] | None = None,
) -> str:
    """Route workflow success to Learning Progress Dashboard and failures to Operational Alert."""
    if job_status.strip().lower() == "success":
        return build_progress_dashboard_message(
            item_id=item_id,
            status=status,
            evidence_url=evidence_url,
            dry_run=dry_run,
            workflow_url=workflow_url,
            dashboard_url=dashboard_url,
            progress_data=progress_data,
        )
    return build_operational_alert_message(
        job_status=job_status,
        item_id=item_id,
        status=status,
        dry_run=dry_run,
        workflow_url=workflow_url,
    )


def send_telegram_message(
    *,
    bot_token: str,
    chat_id: str,
    text: str,
    parse_mode: str = "HTML",
    timeout_seconds: float = 15.0,
) -> dict[str, Any]:
    """Post an HTML-formatted message to Telegram Bot API sendMessage."""
    url = f"https://api.telegram.org/bot{bot_token.strip()}/sendMessage"
    payload_obj: dict[str, Any] = {
        "chat_id": chat_id.strip(),
        "text": text[:TELEGRAM_MAX_TEXT],
        "disable_web_page_preview": True,
    }
    if parse_mode:
        payload_obj["parse_mode"] = parse_mode

    payload = json.dumps(payload_obj, ensure_ascii=True).encode("utf-8")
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

    raw_progress_path = os.environ.get("PROGRESS_JSON_PATH", "").strip()
    progress_path = Path(raw_progress_path) if raw_progress_path else DEFAULT_PROGRESS_PATH
    progress_data = load_progress_snapshot(progress_path)

    dry_run = os.environ.get("INPUT_DRY_RUN", "false").strip().lower() == "true"
    message = build_telegram_message(
        job_status=os.environ.get("JOB_STATUS", "failure"),
        item_id=os.environ.get("INPUT_ITEM_ID", ""),
        status=os.environ.get("INPUT_STATUS", ""),
        evidence_url=os.environ.get("INPUT_EVIDENCE_URL", ""),
        dry_run=dry_run,
        workflow_url=os.environ.get("WORKFLOW_URL", ""),
        dashboard_url=os.environ.get("DASHBOARD_URL", ""),
        progress_data=progress_data,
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
