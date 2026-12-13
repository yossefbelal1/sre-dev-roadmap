#!/usr/bin/env python3
"""Send sanitized GitHub Actions notifications to Telegram.

Uses Python standard library only so it runs cleanly in GitHub Actions without
extra pip dependencies. Keeps educational progress dashboard updates strictly
separated from operational failure/cancellation alerts, escapes all dynamic
content for Telegram HTML mode, and never leaks secrets.
"""

from __future__ import annotations

import contextlib
import html
import json
import math
import os
import re
import sys
import time
import urllib.error
import urllib.request
from collections.abc import Callable
from pathlib import Path
from typing import Any

TELEGRAM_MAX_TEXT = 4096
DEFAULT_PROGRESS_PATH = Path(__file__).resolve().parent.parent / "static" / "data" / "progress.json"
DEFAULT_MAX_ATTEMPTS = 4
DEFAULT_BASE_BACKOFF_SECONDS = 1.0
DEFAULT_MAX_BACKOFF_SECONDS = 16.0
DEFAULT_MAX_RETRY_AFTER_SECONDS = 30.0
RETRYABLE_HTTP_STATUS_CODES = frozenset({408, 429})

_SECRET_SCRUB_PATTERNS = (
    re.compile(r"(?<=api\.telegram\.org/bot)[^/\s]+"),
    re.compile(r"\b\d{6,}:[A-Za-z0-9_-]{20,}\b"),
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),
    re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"\bsl\.[A-Za-z0-9._\-]{12,}"),
)

_LAST_SEND_ATTEMPTS = 0


class TelegramDeliveryError(RuntimeError):
    """Sanitized Telegram delivery failure carrying non-secret diagnostics."""

    def __init__(
        self,
        message: str,
        *,
        http_status: int | None = None,
        error_class: str = "DeliveryError",
        attempts: int = 1,
        retryable: bool = False,
    ) -> None:
        super().__init__(message)
        self.http_status = http_status
        self.error_class = error_class
        self.attempts = attempts
        self.retryable = retryable


def scrub_notification_text(text: str, extra_secrets: tuple[str, ...] = ()) -> str:
    """Redact bot tokens or credential patterns before formatting or logging."""
    cleaned = text
    for secret in extra_secrets:
        if not secret:
            continue
        cleaned = cleaned.replace(secret, "[REDACTED]")
        stripped = secret.strip()
        if stripped and stripped != secret:
            cleaned = cleaned.replace(stripped, "[REDACTED]")
    for pattern in _SECRET_SCRUB_PATTERNS:
        cleaned = pattern.sub("[REDACTED]", cleaned)
    return cleaned


def _esc(value: object) -> str:
    """Scrub secret patterns and escape text safely for Telegram HTML parse_mode."""
    return html.escape(scrub_notification_text(str(value)), quote=True)


def _js_math_round(value: float) -> int:
    """Match JavaScript Math.round() behavior used by the Dashboard TypeScript metrics."""
    return math.floor(value + 0.5)


def _is_section_satisfied(item: dict[str, Any]) -> bool:
    if item.get("category") in {"section", "extension_section"}:
        return item.get("status") in {"Reviewed", "Completed"}
    return item.get("status") == "Completed"


def _is_item_studied(item: dict[str, Any]) -> bool:
    stages = item.get("study_stages")
    if isinstance(stages, dict) and isinstance(stages.get("studied"), bool):
        return bool(stages["studied"])
    return item.get("status") in {"Studied", "Quiz Completed", "Reviewed", "Completed"}


def summarize_group(items: list[dict[str, Any]]) -> dict[str, int]:
    """Mirror src/data/progressMetrics.ts learning workflow metrics."""
    applicable = [it for it in items if it.get("applicable", True) is not False]
    total = len(applicable)
    if total == 0:
        return {
            "total": 0,
            "completed": 0,
            "studied": 0,
            "in_progress": 0,
            "needs_review": 0,
            "blocked": 0,
            "not_started": 0,
            "strict_pct": 0,
            "studied_pct": 0,
        }

    completed = sum(1 for it in applicable if _is_section_satisfied(it))
    studied = sum(1 for it in applicable if _is_item_studied(it))
    in_progress = sum(1 for it in applicable if it.get("status") == "In Progress")
    needs_review = sum(1 for it in applicable if it.get("status") == "Needs Review")
    blocked = sum(1 for it in applicable if it.get("status") == "Blocked")
    not_started = sum(1 for it in applicable if it.get("status") == "Not Started")

    return {
        "total": total,
        "completed": completed,
        "studied": studied,
        "in_progress": in_progress,
        "needs_review": needs_review,
        "blocked": blocked,
        "not_started": not_started,
        "strict_pct": _js_math_round((completed / total) * 100),
        "studied_pct": _js_math_round((studied / total) * 100),
    }


def _module_number(item_id: str) -> int | None:
    m = re.match(r"^module-0?(\d+)$", item_id)
    if m:
        return int(m.group(1))
    m = re.match(r"^(?:sec|ext)-(\d+)-", item_id)
    if m:
        return int(m.group(1))
    m = re.match(r"^(?:quiz|interview|lab)-m(\d+)$", item_id)
    if m:
        return int(m.group(1))
    m = re.match(r"^hivebox-phase-(\d+)$", item_id)
    if m:
        return int(m.group(1))
    m = re.match(r"^m(\d+)-", item_id)
    if m:
        return int(m.group(1))
    return None


def _get_module_sections(items: list[dict[str, Any]], module_num: int) -> list[dict[str, Any]]:
    prefix = f"sec-{module_num}-"
    return [
        it
        for it in items
        if it.get("category") == "section" and str(it.get("id", "")).startswith(prefix)
    ]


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
    target_mod_num = _module_number(target_item_id)
    if target_mod_num is not None:
        target_mod_id = f"module-{target_mod_num:02d}"
        for mod in modules:
            if mod.get("id") == target_mod_id:
                return mod
    for preferred_status in ("In Progress", "Needs Review", "Not Started", "Completed"):
        for mod in modules:
            if mod.get("status") == preferred_status:
                return mod
    return modules[0] if modules else None


def _summarize_subtopic_coverage(sections: list[dict[str, Any]]) -> tuple[int, int]:
    checked = 0
    total = 0
    for sec in sections:
        cov = sec.get("subtopic_coverage")
        if isinstance(cov, dict) and isinstance(cov.get("checked"), int) and isinstance(cov.get("total"), int):
            checked += cov["checked"]
            total += cov["total"]
    return checked, total


def _short_module_label(
    mod: dict[str, Any],
    sections_summary: dict[str, int],
    sections: list[dict[str, Any]] | None = None,
) -> str:
    mod_id = str(mod.get("id", ""))
    mod_num = _module_number(mod_id)
    prefix = f"M{mod_num}" if mod_num is not None else mod_id
    detail = f"{sections_summary['completed']}/{sections_summary['total']} sections"
    if sections_summary["studied"] > sections_summary["completed"]:
        detail = f"{sections_summary['completed']}/{sections_summary['total']} reviewed, {sections_summary['studied']}/{sections_summary['total']} studied"
    if sections:
        cov_checked, cov_total = _summarize_subtopic_coverage(sections)
        if cov_total > 0:
            detail = f"{detail}, {cov_checked}/{cov_total} subtopics"
    return f"{prefix}: {mod.get('status', 'Unknown')} ({detail})"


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
    cur_num = _module_number(str(current_module.get("id", ""))) if current_module else None
    cur_sections = _get_module_sections(items, cur_num) if cur_num is not None else []

    # Priority 1: Active supporting practical recall lab / checkpoint
    for it in items:
        if (
            it.get("category") in {"supporting", "topic", "lab"}
            and it.get("status") == "In Progress"
            and (cur_num is None or _module_number(str(it.get("id", ""))) in (None, cur_num))
        ):
            return f"{it.get('title')} ({it.get('status')})"

    # Priority 2: Quiz Completed / Studied sections waiting for Adaptive Section Assessment or answer review
    for it in cur_sections:
        if it.get("status") == "Quiz Completed":
            return f"Review Adaptive Section Assessment answers for {it.get('title')}"
    for it in cur_sections:
        if it.get("status") == "Studied":
            return f"Complete Adaptive Section Assessment for {it.get('title')}"

    # Priority 3: Active In Progress official Section in current module
    for it in cur_sections:
        if it.get("status") == "In Progress":
            return f"{it.get('title')} (Official Section - In Progress)"

    # Priority 4: Remaining official Needs Review / Not Started sections in current module
    for preferred in ("Needs Review", "Not Started"):
        for it in cur_sections:
            if it.get("status") == preferred:
                return f"{it.get('title')} ({it.get('status')})"

    # Priority 4: Unfinished module gates or R0
    for gate_id in ("quiz-m2", "interview-m2", "interview-m1", "hivebox-phase-1", "gate-r0", "hivebox-phase-3", "module-03"):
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
        all_sections = [it for it in items if it.get("category") == "section"]
        overall_summary = summarize_group(all_sections)
        ext_sections = [it for it in items if it.get("category") == "extension_section"]
        ext_summary = summarize_group(ext_sections)

        target_item = next((it for it in items if it.get("id") == item_id.strip()), None)
        current_mod = _find_current_module(modules, item_id.strip())
        cur_mod_num = _module_number(str(current_mod.get("id", ""))) if current_mod else None
        if current_mod is not None and cur_mod_num is not None:
            cur_sections = _get_module_sections(items, cur_mod_num)
            current_mod_summary = summarize_group(cur_sections) if cur_sections else summarize_group([current_mod])
            current_mod_label = str(current_mod.get("title") or current_mod.get("id"))
            current_mod_status = str(current_mod.get("status") or "Unknown")
        else:
            cur_sections = []
            current_mod_summary = None
            current_mod_label = "Unavailable"
            current_mod_status = "Unknown"

        stage_label = str(exp.get("learning_stage") or "Unavailable")
        active_sec = next(
            (s for s in cur_sections if s.get("status") == "In Progress"),
            next((s for s in cur_sections if s.get("status") == "Needs Review"), cur_sections[0] if cur_sections else None),
        )
        active_supporting = next(
            (it for it in items if it.get("category") == "supporting" and it.get("status") == "In Progress"),
            None,
        )

        if target_item and target_item.get("category") == "section":
            section_label = str(target_item.get("title") or stage_label)
            topic_label = (
                str(active_supporting.get("title"))
                if active_supporting
                else str(target_item.get("track") or "Official Section")
            )
        else:
            section_label = (
                str(active_sec.get("title"))
                if active_sec
                else (str(target_item.get("track")) if target_item and target_item.get("track") else stage_label)
            )
            topic_label = (
                str(target_item.get("title"))
                if target_item and target_item.get("title")
                else (str(active_supporting.get("title")) if active_supporting else (item_id.strip() or "Unavailable"))
            )

        location_line = (
            f"{_esc(current_mod_label)} -&gt; {_esc(section_label)} -&gt; {_esc(topic_label)}"
        )

        if current_mod_summary is not None:
            cov_checked, cov_total = _summarize_subtopic_coverage(cur_sections)
            subtopic_note = f"; {cov_checked}/{cov_total} subtopics checked" if cov_total > 0 else ""
            studied_note = (
                f"; {current_mod_summary['studied']}/{current_mod_summary['total']} studied"
                if current_mod_summary["studied"] > current_mod_summary["completed"]
                else ""
            )
            stage_pct_line = (
                f"• Current Learning Stage ({_esc(stage_label)}): "
                f"<b>{current_mod_summary['strict_pct']}%</b> official sections "
                f"({current_mod_summary['completed']}/{current_mod_summary['total']}, {_esc(current_mod_status)})"
            )
            mod_pct_line = (
                f"• Current Module ({_esc(current_mod_label)}): "
                f"<b>{current_mod_summary['strict_pct']}%</b> "
                f"({current_mod_summary['completed']}/{current_mod_summary['total']} sections{studied_note}{subtopic_note})"
            )
        else:
            stage_pct_line = f"• Current Learning Stage ({_esc(stage_label)}): Data unavailable"
            mod_pct_line = "• Current Module: Data unavailable"

        roadmap_pct_line = (
            f"• Dynamic DevOps Roadmap (M1-M7): "
            f"<b>{overall_summary['strict_pct']}%</b> reviewed "
            f"({overall_summary['completed']}/{overall_summary['total']} official sections; "
            f"<b>{overall_summary['studied']}/{overall_summary['total']}</b> studied)"
        )
        ext_pct_line = (
            f"• SRE Dev Extension (Track B): "
            f"<b>{ext_summary['strict_pct']}%</b> reviewed "
            f"({ext_summary['completed']}/{ext_summary['total']} sections; "
            f"{ext_summary['studied']}/{ext_summary['total']} studied)"
        )

        mod_lines = []
        for m in modules:
            m_num = _module_number(str(m.get("id", "")))
            m_secs = _get_module_sections(items, m_num) if m_num is not None else []
            m_sum = summarize_group(m_secs)
            mod_lines.append(f"• {_esc(_short_module_label(m, m_sum, m_secs))}")
        if not mod_lines:
            mod_lines = ["• Module statuses unavailable"]

        latest_achievement = _latest_confirmed_achievement(progress_data)
        next_step = _next_recommended_step(items, current_mod)

        lines.extend(
            [
                "",
                f"<b>Location:</b> {location_line}",
                "",
                "<b>Learning Progress:</b>",
                stage_pct_line,
                mod_pct_line,
                roadmap_pct_line,
                ext_pct_line,
                "",
                "<b>Main Modules:</b>",
                *mod_lines,
                "",
                f"<b>Latest Confirmed Update:</b> {_esc(latest_achievement)}",
                f"<b>Next Recommended Step:</b> {_esc(next_step)}",
                "",
                "<i>Note: Official percentage counts Reviewed/Completed official Sections (not video completion alone); Studied % and SRE Dev Extension are tracked separately.</i>",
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


def _is_retryable_http_status(code: int) -> bool:
    return code in RETRYABLE_HTTP_STATUS_CODES or 500 <= code < 600


def _extract_retry_after_seconds(
    exc: urllib.error.HTTPError,
    max_retry_after_seconds: float,
) -> float | None:
    """Parse bounded Retry-After seconds from HTTP header or Telegram JSON body."""
    headers = getattr(exc, "headers", None)
    if headers is not None and hasattr(headers, "get"):
        raw_header = headers.get("Retry-After")
        if raw_header is not None:
            try:
                parsed_header = float(str(raw_header).strip())
            except ValueError:
                parsed_header = math.nan
            if math.isfinite(parsed_header) and parsed_header >= 0:
                return min(parsed_header, max_retry_after_seconds)

    if hasattr(exc, "read"):
        try:
            body_raw = exc.read()
        except OSError:
            body_raw = b""
        if body_raw:
            body_text = (
                body_raw.decode("utf-8", errors="replace")
                if isinstance(body_raw, bytes)
                else str(body_raw)
            )
            try:
                body_json = json.loads(body_text)
            except json.JSONDecodeError:
                body_json = None
            if isinstance(body_json, dict):
                params = body_json.get("parameters")
                if isinstance(params, dict):
                    retry_after = params.get("retry_after")
                    if (
                        isinstance(retry_after, (int, float))
                        and not isinstance(retry_after, bool)
                        and math.isfinite(float(retry_after))
                        and float(retry_after) >= 0
                    ):
                        return min(float(retry_after), max_retry_after_seconds)
    return None


def _compute_retry_delay(
    *,
    attempt: int,
    http_status: int | None,
    exc: BaseException,
    base_backoff_seconds: float,
    max_backoff_seconds: float,
    max_retry_after_seconds: float,
) -> float:
    exp_delay = min(
        max(0.0, base_backoff_seconds) * (2 ** max(0, attempt - 1)),
        max(0.0, max_backoff_seconds),
    )
    if http_status == 429 and isinstance(exc, urllib.error.HTTPError):
        retry_after = _extract_retry_after_seconds(exc, max(0.0, max_retry_after_seconds))
        if retry_after is not None:
            return retry_after
    return exp_delay


def send_telegram_message(
    *,
    bot_token: str,
    chat_id: str,
    text: str,
    parse_mode: str = "HTML",
    timeout_seconds: float = 15.0,
    max_attempts: int = DEFAULT_MAX_ATTEMPTS,
    base_backoff_seconds: float = DEFAULT_BASE_BACKOFF_SECONDS,
    max_backoff_seconds: float = DEFAULT_MAX_BACKOFF_SECONDS,
    max_retry_after_seconds: float = DEFAULT_MAX_RETRY_AFTER_SECONDS,
    sleep_fn: Callable[[float], None] | None = None,
) -> dict[str, Any]:
    """Post an HTML-formatted message to Telegram Bot API with bounded retries."""
    global _LAST_SEND_ATTEMPTS
    token = bot_token.strip()
    secret_tuple = (bot_token, token) if token != bot_token else (bot_token,)
    attempts_limit = max(1, max_attempts)
    sleeper = sleep_fn if sleep_fn is not None else time.sleep

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload_obj: dict[str, Any] = {
        "chat_id": chat_id.strip(),
        "text": text[:TELEGRAM_MAX_TEXT],
        "disable_web_page_preview": True,
    }
    if parse_mode:
        payload_obj["parse_mode"] = parse_mode

    payload = json.dumps(payload_obj, ensure_ascii=True).encode("utf-8")
    _LAST_SEND_ATTEMPTS = 0

    for attempt in range(1, attempts_limit + 1):
        _LAST_SEND_ATTEMPTS = attempt
        req = urllib.request.Request(
            url,
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout_seconds) as resp:
                raw_status = getattr(resp, "status", None)
                if raw_status is None and hasattr(resp, "getcode"):
                    raw_status = resp.getcode()
                http_status = int(raw_status) if isinstance(raw_status, int) else 200
                raw_resp = resp.read().decode("utf-8", errors="replace")
                try:
                    parsed = json.loads(raw_resp)
                except json.JSONDecodeError:
                    raise TelegramDeliveryError(
                        "Telegram API returned invalid JSON response.",
                        http_status=http_status,
                        error_class="InvalidJSONResponse",
                        attempts=attempt,
                        retryable=False,
                    ) from None
                if not isinstance(parsed, dict) or not parsed.get("ok"):
                    raise TelegramDeliveryError(
                        "Telegram API returned non-ok response.",
                        http_status=http_status,
                        error_class="NonOkResponse",
                        attempts=attempt,
                        retryable=False,
                    )
                return parsed
        except urllib.error.HTTPError as exc:
            code = int(exc.code)
            retryable = _is_retryable_http_status(code)
            delay = 0.0
            if retryable and attempt < attempts_limit:
                delay = _compute_retry_delay(
                    attempt=attempt,
                    http_status=code,
                    exc=exc,
                    base_backoff_seconds=base_backoff_seconds,
                    max_backoff_seconds=max_backoff_seconds,
                    max_retry_after_seconds=max_retry_after_seconds,
                )
            with contextlib.suppress(OSError):
                exc.close()
            if not retryable or attempt >= attempts_limit:
                raise TelegramDeliveryError(
                    f"Telegram API HTTP error: status={code} (attempts={attempt})",
                    http_status=code,
                    error_class=f"HTTPError_{code}",
                    attempts=attempt,
                    retryable=retryable,
                ) from None
            sleeper(delay)
        except urllib.error.URLError as exc:
            safe_reason = scrub_notification_text(str(exc.reason), secret_tuple)
            if attempt >= attempts_limit:
                raise TelegramDeliveryError(
                    f"Telegram API network error after {attempt} attempt(s): {safe_reason}",
                    http_status=None,
                    error_class="URLError",
                    attempts=attempt,
                    retryable=True,
                ) from None
            delay = _compute_retry_delay(
                attempt=attempt,
                http_status=None,
                exc=exc,
                base_backoff_seconds=base_backoff_seconds,
                max_backoff_seconds=max_backoff_seconds,
                max_retry_after_seconds=max_retry_after_seconds,
            )
            sleeper(delay)
        except (TimeoutError, OSError) as exc:
            safe_err = scrub_notification_text(str(exc), secret_tuple)
            err_cls = type(exc).__name__
            if attempt >= attempts_limit:
                raise TelegramDeliveryError(
                    f"Telegram API transport error ({err_cls}) after {attempt} attempt(s): {safe_err}",
                    http_status=None,
                    error_class=err_cls,
                    attempts=attempt,
                    retryable=True,
                ) from None
            delay = _compute_retry_delay(
                attempt=attempt,
                http_status=None,
                exc=exc,
                base_backoff_seconds=base_backoff_seconds,
                max_backoff_seconds=max_backoff_seconds,
                max_retry_after_seconds=max_retry_after_seconds,
            )
            sleeper(delay)

    raise TelegramDeliveryError(
        "Telegram API delivery exhausted retry budget.",
        http_status=None,
        error_class="RetryExhausted",
        attempts=attempts_limit,
        retryable=True,
    )


def build_operational_summary(
    *,
    outcome: str,
    job_status: str,
    item_id: str,
    status: str,
    dry_run: bool,
    attempts: int,
    http_status: int | None = None,
    error_class: str | None = None,
    extra_secrets: tuple[str, ...] = (),
) -> dict[str, Any]:
    """Create a sanitized operational summary record safe for logs and GITHUB_STEP_SUMMARY."""
    return {
        "outcome": scrub_notification_text(outcome, extra_secrets),
        "job_status": scrub_notification_text(job_status.strip() or "unknown", extra_secrets),
        "mode": "dry_run" if dry_run else "live",
        "item_id": scrub_notification_text(item_id.strip() or "unknown", extra_secrets),
        "target_status": scrub_notification_text(status.strip() or "unknown", extra_secrets),
        "attempts": attempts,
        "http_status": http_status,
        "error_class": (
            scrub_notification_text(error_class, extra_secrets) if error_class else None
        ),
    }


def format_step_summary_markdown(summary: dict[str, Any]) -> str:
    """Render a sanitized Markdown summary block for GITHUB_STEP_SUMMARY."""
    http_val = summary["http_status"] if summary.get("http_status") is not None else "n/a"
    err_val = summary["error_class"] if summary.get("error_class") else "none"
    lines = [
        "### Telegram Notification Summary",
        "",
        f"- **Outcome:** `{summary['outcome']}`",
        f"- **Upstream Job Status:** `{summary['job_status']}`",
        f"- **Mode:** `{summary['mode']}`",
        f"- **Target:** `{summary['item_id']}` -> `{summary['target_status']}`",
        f"- **Attempts:** `{summary['attempts']}`",
        f"- **HTTP Status:** `{http_val}`",
        f"- **Error Class:** `{err_val}`",
        "",
    ]
    return "\n".join(lines)


def write_github_step_summary(
    summary: dict[str, Any],
    summary_path: str | Path | None = None,
) -> bool:
    """Append sanitized operational summary to GITHUB_STEP_SUMMARY when configured."""
    raw_path = (
        str(summary_path).strip()
        if summary_path is not None
        else os.environ.get("GITHUB_STEP_SUMMARY", "").strip()
    )
    if not raw_path:
        return False
    target = Path(raw_path)
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("a", encoding="utf-8") as fh:
            fh.write(format_step_summary_markdown(summary))
        return True
    except OSError as exc:
        print(
            f"[TELEGRAM WARN] Failed to write GITHUB_STEP_SUMMARY: {type(exc).__name__}",
            file=sys.stderr,
        )
        return False


def _emit_summary(summary: dict[str, Any]) -> None:
    print(f"[TELEGRAM SUMMARY] {json.dumps(summary, sort_keys=True)}")
    write_github_step_summary(summary)


def main() -> int:
    global _LAST_SEND_ATTEMPTS
    bot_token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    secrets = tuple(
        s for s in (bot_token, chat_id if len(chat_id) >= 6 else "") if s
    )

    job_status = os.environ.get("JOB_STATUS", "failure")
    item_id = os.environ.get("INPUT_ITEM_ID", "")
    status = os.environ.get("INPUT_STATUS", "")
    evidence_url = os.environ.get("INPUT_EVIDENCE_URL", "")
    dry_run = os.environ.get("INPUT_DRY_RUN", "false").strip().lower() == "true"

    raw_progress_path = os.environ.get("PROGRESS_JSON_PATH", "").strip()
    progress_path = Path(raw_progress_path) if raw_progress_path else DEFAULT_PROGRESS_PATH
    progress_data = load_progress_snapshot(progress_path)

    message = build_telegram_message(
        job_status=job_status,
        item_id=item_id,
        status=status,
        evidence_url=evidence_url,
        dry_run=dry_run,
        workflow_url=os.environ.get("WORKFLOW_URL", ""),
        dashboard_url=os.environ.get("DASHBOARD_URL", ""),
        progress_data=progress_data,
    )

    if dry_run:
        summary = build_operational_summary(
            outcome="skipped_dry_run",
            job_status=job_status,
            item_id=item_id,
            status=status,
            dry_run=True,
            attempts=0,
            extra_secrets=secrets,
        )
        print(
            "[TELEGRAM SKIPPED] Dry-run mode enabled; "
            f"formatted preview ({len(message)} chars) without sending."
        )
        _emit_summary(summary)
        return 0

    if not bot_token or not chat_id:
        summary = build_operational_summary(
            outcome="skipped_unconfigured",
            job_status=job_status,
            item_id=item_id,
            status=status,
            dry_run=False,
            attempts=0,
            extra_secrets=secrets,
        )
        print("[TELEGRAM SKIPPED] TELEGRAM_BOT_TOKEN or TELEGRAM_CHAT_ID not configured.")
        _emit_summary(summary)
        return 0

    _LAST_SEND_ATTEMPTS = 0
    try:
        send_telegram_message(bot_token=bot_token, chat_id=chat_id, text=message)
    except TelegramDeliveryError as exc:
        safe_msg = scrub_notification_text(str(exc), secrets)
        summary = build_operational_summary(
            outcome="failed",
            job_status=job_status,
            item_id=item_id,
            status=status,
            dry_run=False,
            attempts=exc.attempts,
            http_status=exc.http_status,
            error_class=exc.error_class,
            extra_secrets=secrets,
        )
        _emit_summary(summary)
        print(f"[TELEGRAM ERROR] {safe_msg}", file=sys.stderr)
        return 1
    except RuntimeError as exc:
        safe_msg = scrub_notification_text(str(exc), secrets)
        summary = build_operational_summary(
            outcome="failed",
            job_status=job_status,
            item_id=item_id,
            status=status,
            dry_run=False,
            attempts=max(1, _LAST_SEND_ATTEMPTS),
            http_status=None,
            error_class=type(exc).__name__,
            extra_secrets=secrets,
        )
        _emit_summary(summary)
        print(f"[TELEGRAM ERROR] {safe_msg}", file=sys.stderr)
        return 1

    summary = build_operational_summary(
        outcome="sent",
        job_status=job_status,
        item_id=item_id,
        status=status,
        dry_run=False,
        attempts=max(1, _LAST_SEND_ATTEMPTS),
        http_status=200,
        error_class=None,
        extra_secrets=secrets,
    )
    print("[TELEGRAM OK] Workflow notification delivered.")
    _emit_summary(summary)
    return 0


if __name__ == "__main__":
    sys.exit(main())
