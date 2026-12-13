"""Standalone health watchdog, deduplicated incident state, and optional Telegram alerting."""

from __future__ import annotations

import hashlib
import html
import json
import logging
from collections.abc import Mapping, Sequence
from datetime import datetime, timezone
from typing import Any, Protocol, runtime_checkable

import httpx

from dropbox_sync.config import SyncSettings
from dropbox_sync.db import SyncStore
from dropbox_sync.logging_utils import scrub_text
from dropbox_sync.models import WatchdogAlertState

logger = logging.getLogger("dropbox_sync.watchdog")

DEFAULT_ALERT_KEY = "dropbox_sync_watchdog"
TELEGRAM_MAX_TEXT = 4096


class TelegramDeliveryError(RuntimeError):
    """Raised when Telegram operational alert delivery fails."""


@runtime_checkable
class TelegramNotifier(Protocol):
    """Abstract interface for sending sanitized operational alerts to Telegram."""

    async def send_message(self, text: str) -> None:
        """Send an HTML-formatted message to the configured operational chat."""
        ...


class HttpxTelegramNotifier:
    """Async Telegram Bot API sendMessage client with strict token scrubbing."""

    def __init__(
        self,
        *,
        bot_token: str,
        chat_id: str,
        api_base: str = "https://api.telegram.org",
        http_client: httpx.AsyncClient | None = None,
        timeout_seconds: float = 15.0,
    ) -> None:
        self._bot_token = bot_token.strip()
        self._chat_id = chat_id.strip()
        self._api_base = api_base.strip().rstrip("/") or "https://api.telegram.org"
        self._owns_client = http_client is None
        self._client = http_client or httpx.AsyncClient(timeout=timeout_seconds)

    async def aclose(self) -> None:
        """Close the underlying httpx client if owned by this notifier."""
        if self._owns_client:
            await self._client.aclose()

    async def send_message(self, text: str) -> None:
        """Send an HTML message via Telegram Bot API without leaking bot tokens."""
        if not self._bot_token or not self._chat_id:
            raise TelegramDeliveryError("Telegram bot token and chat_id must be configured.")

        url = f"{self._api_base}/bot{self._bot_token}/sendMessage"
        payload = {
            "chat_id": self._chat_id,
            "text": text[:TELEGRAM_MAX_TEXT],
            "parse_mode": "HTML",
            "disable_web_page_preview": True,
        }
        try:
            response = await self._client.post(url, json=payload)
        except (httpx.TimeoutException, httpx.TransportError) as exc:
            safe_reason = scrub_text(str(exc), extra_secrets=(self._bot_token,))
            raise TelegramDeliveryError(
                f"Telegram API network error ({type(exc).__name__}): {safe_reason}"
            ) from None

        if response.status_code != 200:
            raise TelegramDeliveryError(
                f"Telegram API returned HTTP status={response.status_code}."
            )

        try:
            data = response.json()
        except ValueError:
            raise TelegramDeliveryError("Telegram API returned non-JSON response.") from None

        if not isinstance(data, dict) or data.get("ok") is not True:
            raise TelegramDeliveryError("Telegram API returned ok=false.")


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _ensure_utc(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def compute_degraded_fingerprint(degraded_ids: Mapping[str, Sequence[int]]) -> str:
    """Compute a deterministic hash representing active degraded item IDs."""
    if not any(degraded_ids.values()):
        return ""
    canonical = json.dumps(
        {key: list(values) for key, values in sorted(degraded_ids.items())},
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:24]


def _esc(value: object, extra_secrets: Sequence[str] = ()) -> str:
    return html.escape(scrub_text(str(value), extra_secrets=extra_secrets), quote=True)


def build_watchdog_alert_message(
    *,
    event: str,
    summary: Mapping[str, Any],
    evaluated_at: datetime,
    extra_secrets: Sequence[str] = (),
) -> str:
    """Format a sanitized HTML operational alert (zero paths, bodies, or tokens)."""
    webhook_jobs = summary["webhook_jobs"]
    outbox = summary["github_outbox"]
    mp_outbox = summary.get("master_profile_outbox", {})
    incidents = summary["integrity_incidents"]
    reasons = summary["degraded_reasons"]

    if event == "recovered":
        title = "[RECOVERY] dropbox-sync health restored"
    elif event == "degraded_changed":
        title = "[OPERATIONAL ALERT] dropbox-sync degraded state updated"
    elif event == "degraded_reminder":
        title = "[OPERATIONAL ALERT] dropbox-sync still degraded"
    else:
        title = "[OPERATIONAL ALERT] dropbox-sync degraded"

    reasons_text = ", ".join(str(r) for r in reasons) if reasons else "none"
    oldest_age = outbox.get("oldest_pending_age_seconds")
    oldest_str = f"{oldest_age}s" if oldest_age is not None else "n/a"
    latest_kind = incidents.get("latest_kind") or "none"
    latest_at = incidents.get("latest_at") or "n/a"

    lines = [
        f"<b>{_esc(title, extra_secrets)}</b>",
        f"<b>Event:</b> <code>{_esc(event, extra_secrets)}</code>",
        f"<b>Reasons:</b> {_esc(reasons_text, extra_secrets)}",
        (
            "<b>Webhook Jobs:</b> "
            f"pending={int(webhook_jobs['pending'])}, "
            f"processing={int(webhook_jobs['processing'])}, "
            f"failed={int(webhook_jobs['failed'])}, "
            f"dead_letter={int(webhook_jobs['dead_letter'])}"
        ),
        (
            "<b>GitHub Outbox:</b> "
            f"pending={int(outbox['pending'])}, "
            f"stuck={int(outbox['stuck_pending'])}, "
            f"dead_letter={int(outbox['dead_letter'])}, "
            f"dispatched={int(outbox['dispatched'])}, "
            f"oldest_pending_age={_esc(oldest_str, extra_secrets)}"
        ),
        (
            "<b>Master Profile Outbox:</b> "
            f"pending={int(mp_outbox.get('pending', 0))}, "
            f"stuck={int(mp_outbox.get('stuck_pending', 0))}, "
            f"dead_letter={int(mp_outbox.get('dead_letter', 0))}, "
            f"appended={int(mp_outbox.get('appended', 0)) + int(mp_outbox.get('already_recorded', 0))}"  # noqa: E501
        ),
        (
            "<b>Integrity Incidents:</b> "
            f"unacknowledged={int(incidents['unacknowledged'])}, "
            f"recent={int(incidents['recent'])}, "
            f"total={int(incidents['total'])}, "
            f"latest_kind={_esc(latest_kind, extra_secrets)}, "
            f"latest_at={_esc(latest_at, extra_secrets)}"
        ),
        f"<b>Evaluated At:</b> {_esc(evaluated_at.isoformat(), extra_secrets)}",
    ]
    return "\n".join(lines)[:TELEGRAM_MAX_TEXT]


async def run_watchdog(
    store: SyncStore,
    settings: SyncSettings,
    *,
    notifier: TelegramNotifier | None = None,
    alert_key: str = DEFAULT_ALERT_KEY,
    outbox_stuck_seconds: float | None = None,
    cooldown_seconds: float | None = None,
    now: datetime | None = None,
) -> dict[str, Any]:
    """Evaluate dropbox-sync health, apply deduplication/cooldown, and optionally alert."""
    now_dt = _ensure_utc(now or _utc_now())
    stuck_threshold = (
        outbox_stuck_seconds if outbox_stuck_seconds is not None else settings.outbox_stuck_seconds
    )
    resolved_cooldown = (
        cooldown_seconds if cooldown_seconds is not None else settings.watchdog_cooldown_seconds
    )

    summary = store.get_health_summary(
        outbox_stuck_seconds=stuck_threshold,
        incident_recent_seconds=settings.incident_recent_seconds,
        master_profile_enabled=settings.master_profile_enabled,
        now=now_dt,
    )
    degraded_ids = store.get_degraded_item_ids(
        outbox_stuck_seconds=stuck_threshold,
        master_profile_enabled=settings.master_profile_enabled,
        now=now_dt,
    )
    is_degraded = bool(summary["degraded"])
    fingerprint = compute_degraded_fingerprint(degraded_ids) if is_degraded else ""
    prev = store.get_watchdog_alert_state(alert_key)

    if is_degraded:
        if prev is None or prev.status != "degraded":
            event = "degraded_opened"
            alert_triggered = True
        elif prev.fingerprint != fingerprint:
            event = "degraded_changed"
            alert_triggered = True
        elif (
            prev.last_alert_at is None
            or (now_dt - prev.last_alert_at).total_seconds() >= resolved_cooldown
        ):
            event = "degraded_reminder"
            alert_triggered = True
        else:
            event = "degraded_suppressed"
            alert_triggered = False
    else:
        if prev is not None and prev.status == "degraded":
            event = "recovered"
            alert_triggered = True
        else:
            event = "healthy"
            alert_triggered = False

    telegram_status = "disabled"
    telegram_sent = False
    telegram_error: str | None = None
    delivery_failed = False

    if settings.watchdog_telegram_enabled:
        if not alert_triggered:
            telegram_status = "skipped_no_alert"
        elif not settings.watchdog_telegram_configured:
            telegram_status = "unconfigured"
            logger.warning(
                "Watchdog Telegram alerting enabled but TELEGRAM_BOT_TOKEN or "
                "TELEGRAM_CHAT_ID is missing",
                extra={"event": event},
            )
        else:
            owns_notifier = notifier is None
            active_notifier: TelegramNotifier = notifier or HttpxTelegramNotifier(
                bot_token=settings.telegram_bot_token,
                chat_id=settings.telegram_chat_id,
            )
            message = build_watchdog_alert_message(
                event=event,
                summary=summary,
                evaluated_at=now_dt,
                extra_secrets=settings.configured_secrets(),
            )
            try:
                await active_notifier.send_message(message)
            except (TelegramDeliveryError, httpx.HTTPError, OSError) as exc:
                safe_error = scrub_text(str(exc), extra_secrets=settings.configured_secrets())
                telegram_status = "error"
                telegram_error = safe_error
                delivery_failed = True
                logger.error(
                    "Watchdog Telegram alert delivery failed",
                    extra={"event": event, "error": safe_error},
                )
            else:
                telegram_status = "sent"
                telegram_sent = True
                logger.info("Watchdog Telegram alert delivered", extra={"event": event})
            finally:
                if owns_notifier and isinstance(active_notifier, HttpxTelegramNotifier):
                    await active_notifier.aclose()

    if is_degraded:
        next_status: str = "degraded"
        next_fingerprint = fingerprint
        next_consecutive = (
            (prev.consecutive_degraded_runs + 1) if (prev and prev.status == "degraded") else 1
        )
        next_last_alert_at = (
            now_dt
            if (alert_triggered and not delivery_failed)
            else (prev.last_alert_at if prev else None)
        )
        next_last_recovered_at = prev.last_recovered_at if prev else None
    else:
        if event == "recovered" and delivery_failed and prev is not None:
            # Preserve degraded status until recovery notification succeeds.
            next_status = "degraded"
            next_fingerprint = prev.fingerprint
            next_consecutive = prev.consecutive_degraded_runs
            next_last_alert_at = prev.last_alert_at
            next_last_recovered_at = prev.last_recovered_at
        else:
            next_status = "healthy"
            next_fingerprint = ""
            next_consecutive = 0
            next_last_alert_at = prev.last_alert_at if prev else None
            next_last_recovered_at = (
                now_dt if event == "recovered" else (prev.last_recovered_at if prev else None)
            )

    persisted_state = WatchdogAlertState(
        alert_key=alert_key,
        status=next_status,  # type: ignore[arg-type]
        fingerprint=next_fingerprint,
        last_alert_at=next_last_alert_at,
        last_recovered_at=next_last_recovered_at,
        last_evaluated_at=now_dt,
        consecutive_degraded_runs=next_consecutive,
        updated_at=now_dt,
    )
    store.upsert_watchdog_alert_state(persisted_state)

    if is_degraded:
        logger.warning(
            "Dropbox sync watchdog detected degraded state",
            extra={
                "event": event,
                "degraded_reasons": summary["degraded_reasons"],
                "suppressed_by_cooldown": event == "degraded_suppressed",
                "telegram_status": telegram_status,
            },
        )
    else:
        logger.info(
            "Dropbox sync watchdog health check passed",
            extra={"event": event, "telegram_status": telegram_status},
        )

    return {
        "command": "watchdog",
        "status": "degraded" if is_degraded else "ok",
        "event": event,
        "alert_triggered": alert_triggered,
        "suppressed_by_cooldown": event == "degraded_suppressed",
        "fingerprint": fingerprint,
        "cooldown_seconds": resolved_cooldown,
        "degraded_reasons": summary["degraded_reasons"],
        "webhook_jobs": summary["webhook_jobs"],
        "github_outbox": summary["github_outbox"],
        "master_profile_outbox": summary["master_profile_outbox"],
        "integrity_incidents": summary["integrity_incidents"],
        "telegram": {
            "enabled": settings.watchdog_telegram_enabled,
            "configured": settings.watchdog_telegram_configured,
            "status": telegram_status,
            "sent": telegram_sent,
            "error": telegram_error,
        },
        "evaluated_at": now_dt.isoformat(),
    }
