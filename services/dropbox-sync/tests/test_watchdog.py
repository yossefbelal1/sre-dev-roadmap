"""Deterministic tests for SyncStore health summary, watchdog deduplication, and alerting."""

from __future__ import annotations

import json
import logging
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import httpx
import pytest

from dropbox_sync import cli
from dropbox_sync.config import SyncSettings
from dropbox_sync.db import SyncStore
from dropbox_sync.models import IntegrityIncident, ProcessingEvent, TrackedFile
from dropbox_sync.watchdog import (
    HttpxTelegramNotifier,
    TelegramDeliveryError,
    run_watchdog,
)


@dataclass
class FakeTelegramNotifier:
    """In-memory mock Telegram notifier recording sent messages."""

    messages: list[str] = field(default_factory=list)
    fail_with: Exception | None = None

    async def send_message(self, text: str) -> None:
        if self.fail_with is not None:
            raise self.fail_with
        self.messages.append(text)


def _seed_outbox_item(
    store: SyncStore,
    *,
    event_key: str,
    item_id: str,
    created_at: datetime,
) -> int:
    ev = ProcessingEvent(
        event_key=event_key,
        event_type="progress_update",
        path_lower=f"/documents/progress updates/{item_id}.md",
        file_id=f"id:{event_key}",
        rev="rev-1",
        content_hash="hash-1",
        status="processed",
        item_id=item_id,
        sanitized_payload_json=json.dumps(
            {
                "item_id": item_id,
                "status": "In Progress",
                "summary": "Worked on module exercise.",
                "confirm_completed": False,
            }
        ),
        created_at=created_at,
    )
    store.commit_sync_batch(processing_events=[ev], now=created_at)
    items = store.list_outbox_items()
    matching = [row for row in items if row.event_key == event_key]
    assert len(matching) == 1
    return matching[0].id


def _seed_incident(
    store: SyncStore,
    *,
    incident_key: str,
    path_lower: str,
    created_at: datetime,
    incident_type: str = "historical_modified",
) -> None:
    inc = IntegrityIncident(
        incident_key=incident_key,
        incident_type=incident_type,  # type: ignore[arg-type]
        severity="critical",
        path_lower=path_lower,
        file_id="id:tampered",
        expected_rev="rev-1",
        observed_rev="rev-2",
        details=f"Sensitive path modified: {path_lower}",
        alert_payload_json=json.dumps({"path_lower": path_lower, "secret": "do-not-leak"}),
        created_at=created_at,
    )
    store.commit_sync_batch(incidents=[inc], now=created_at)


async def test_watchdog_healthy_state_and_recent_pending_outbox(sync_store: SyncStore) -> None:
    now = datetime(2026, 12, 13, 12, 0, 0, tzinfo=timezone.utc)
    _seed_outbox_item(
        sync_store,
        event_key="k-fresh",
        item_id="module-01",
        created_at=now - timedelta(seconds=30),
    )

    settings = SyncSettings(
        dropbox_db_path=":memory:",
        outbox_stuck_seconds=300.0,
    )
    report = await run_watchdog(sync_store, settings, now=now)

    assert report["command"] == "watchdog"
    assert report["status"] == "ok"
    assert report["event"] == "healthy"
    assert report["alert_triggered"] is False
    assert report["suppressed_by_cooldown"] is False
    assert report["degraded_reasons"] == []
    assert report["github_outbox"]["pending"] == 1
    assert report["github_outbox"]["stuck_pending"] == 0
    assert report["github_outbox"]["oldest_pending_age_seconds"] == 30.0
    assert report["telegram"] == {
        "enabled": False,
        "configured": False,
        "status": "disabled",
        "sent": False,
        "error": None,
    }


async def test_watchdog_detects_stuck_pending_outbox(sync_store: SyncStore) -> None:
    now = datetime(2026, 12, 13, 12, 10, 0, tzinfo=timezone.utc)
    _seed_outbox_item(
        sync_store,
        event_key="k-stuck",
        item_id="module-02",
        created_at=now - timedelta(seconds=450),
    )

    settings = SyncSettings(dropbox_db_path=":memory:", outbox_stuck_seconds=300.0)
    report = await run_watchdog(sync_store, settings, now=now)

    assert report["status"] == "degraded"
    assert report["event"] == "degraded_opened"
    assert report["alert_triggered"] is True
    assert report["degraded_reasons"] == ["github_outbox_stuck_pending"]
    assert report["github_outbox"]["stuck_pending"] == 1
    assert report["github_outbox"]["oldest_pending_age_seconds"] == 450.0


async def test_watchdog_detects_outbox_dead_letter_and_webhook_failures(
    sync_store: SyncStore,
) -> None:
    now = datetime(2026, 12, 13, 12, 0, 0, tzinfo=timezone.utc)
    outbox_id = _seed_outbox_item(
        sync_store,
        event_key="k-dead",
        item_id="module-03",
        created_at=now - timedelta(seconds=10),
    )
    sync_store.schedule_outbox_retry(
        outbox_id,
        "Permanent 422",
        delay_seconds=0.0,
        dead_letter_immediately=True,
        now=now,
    )

    job1, _ = sync_store.enqueue_webhook_job("deliv-fail", ["dbid:1"], "sha-1", now=now)
    sync_store.fail_job(job1.id, "Baseline not initialized", now=now)

    job2, _ = sync_store.enqueue_webhook_job("deliv-dl", ["dbid:1"], "sha-2", now=now)
    sync_store.schedule_job_retry(job2.id, "Exhausted", delay_seconds=1.0, max_attempts=1, now=now)

    settings = SyncSettings(dropbox_db_path=":memory:")
    report = await run_watchdog(sync_store, settings, now=now)

    assert report["status"] == "degraded"
    assert set(report["degraded_reasons"]) == {
        "webhook_jobs_failed",
        "webhook_jobs_dead_letter",
        "github_outbox_dead_letter",
    }
    assert report["webhook_jobs"]["failed"] == 1
    assert report["webhook_jobs"]["dead_letter"] == 1
    assert report["github_outbox"]["dead_letter"] == 1


async def test_watchdog_integrity_incidents_sanitized_and_recover_on_rebaseline(
    sync_store: SyncStore,
) -> None:
    t0 = datetime(2026, 12, 13, 12, 0, 0, tzinfo=timezone.utc)
    sensitive_path = "/documents/progress updates/2026-12-13-private-diary-entry.md"
    _seed_incident(
        sync_store,
        incident_key="inc-1",
        path_lower=sensitive_path,
        created_at=t0 - timedelta(minutes=5),
        incident_type="historical_deleted",
    )

    notifier = FakeTelegramNotifier()
    settings = SyncSettings(
        dropbox_db_path=":memory:",
        watchdog_telegram_enabled=True,
        telegram_bot_token="123456789:ABCDEFghijklmnopqrstuvwxyz123456",
        telegram_chat_id="-1001234567890",
    )
    report1 = await run_watchdog(sync_store, settings, notifier=notifier, now=t0)

    assert report1["status"] == "degraded"
    assert report1["degraded_reasons"] == ["integrity_incidents_unacknowledged"]
    assert report1["integrity_incidents"]["total"] == 1
    assert report1["integrity_incidents"]["unacknowledged"] == 1
    assert report1["integrity_incidents"]["recent"] == 1
    assert report1["integrity_incidents"]["latest_kind"] == "historical_deleted"
    assert report1["integrity_incidents"]["latest_severity"] == "critical"
    assert sensitive_path not in json.dumps(report1)
    assert len(notifier.messages) == 1
    assert sensitive_path not in notifier.messages[0]
    assert "historical_deleted" in notifier.messages[0]

    # Operator performs authorized rebaseline at t1 -> incident acknowledged and watchdog recovers.
    t1 = t0 + timedelta(minutes=2)
    sync_store.apply_rebaseline_atomically(
        folder_prefix=settings.dropbox_folder_prefix,
        new_cursor="cursor-rebaselined",
        files=[
            TrackedFile(
                path_lower="/documents/progress updates/clean.md",
                path_display="/Documents/Progress Updates/clean.md",
                file_id="id:clean",
                rev="rev-c1",
                content_hash="hash-c1",
                size=100,
                status="active",
                baseline_established_at=t1,
                last_seen_at=t1,
                rebaselined_at=t1,
            )
        ],
        actor="sre-operator",
        reason="Reviewed and rebaselined",
        now=t1,
    )

    report2 = await run_watchdog(
        sync_store, settings, notifier=notifier, now=t1 + timedelta(seconds=10)
    )
    assert report2["status"] == "ok"
    assert report2["event"] == "recovered"
    assert report2["alert_triggered"] is True
    assert report2["integrity_incidents"]["total"] == 1
    assert report2["integrity_incidents"]["unacknowledged"] == 0
    assert len(notifier.messages) == 2
    assert "[RECOVERY]" in notifier.messages[1]


async def test_watchdog_deduplication_cooldown_state_change_and_recovery(
    sync_store: SyncStore,
) -> None:
    t0 = datetime(2026, 12, 13, 12, 0, 0, tzinfo=timezone.utc)
    outbox_id = _seed_outbox_item(
        sync_store,
        event_key="k-dedup-1",
        item_id="module-01",
        created_at=t0 - timedelta(seconds=400),
    )

    notifier = FakeTelegramNotifier()
    settings = SyncSettings(
        dropbox_db_path=":memory:",
        outbox_stuck_seconds=300.0,
        watchdog_cooldown_seconds=900.0,
        watchdog_telegram_enabled=True,
        telegram_bot_token="123456789:ABCDEFghijklmnopqrstuvwxyz123456",
        telegram_chat_id="-100999888",
    )

    # 1. Initial degraded detection opens alert and delivers once.
    r1 = await run_watchdog(sync_store, settings, notifier=notifier, now=t0)
    assert r1["event"] == "degraded_opened"
    assert r1["alert_triggered"] is True
    assert r1["suppressed_by_cooldown"] is False
    assert len(notifier.messages) == 1

    # 2. Repeated run within cooldown for identical issue (even though age grew) is suppressed.
    r2 = await run_watchdog(sync_store, settings, notifier=notifier, now=t0 + timedelta(seconds=60))
    assert r2["status"] == "degraded"
    assert r2["event"] == "degraded_suppressed"
    assert r2["alert_triggered"] is False
    assert r2["suppressed_by_cooldown"] is True
    assert r2["fingerprint"] == r1["fingerprint"]
    assert r2["telegram"]["status"] == "skipped_no_alert"
    assert len(notifier.messages) == 1

    # 3. A new failure occurs within cooldown -> fingerprint changes -> alerts immediately!
    t2 = t0 + timedelta(seconds=120)
    job, _ = sync_store.enqueue_webhook_job("deliv-new", ["dbid:1"], "sha-new", now=t2)
    sync_store.fail_job(job.id, "Baseline missing", now=t2)
    r3 = await run_watchdog(sync_store, settings, notifier=notifier, now=t2)
    assert r3["event"] == "degraded_changed"
    assert r3["alert_triggered"] is True
    assert r3["fingerprint"] != r1["fingerprint"]
    assert len(notifier.messages) == 2

    # 4. After cooldown expires with unchanged state, reminder alert fires once.
    t3 = t2 + timedelta(seconds=901)
    r4 = await run_watchdog(sync_store, settings, notifier=notifier, now=t3)
    assert r4["event"] == "degraded_reminder"
    assert r4["alert_triggered"] is True
    assert len(notifier.messages) == 3

    # 5. Clear degraded conditions -> recovery alert fires once, subsequent healthy run is silent.
    sync_store.mark_outbox_dispatched(outbox_id, now=t3 + timedelta(seconds=5))
    sync_store.complete_job(job.id, now=t3 + timedelta(seconds=5))
    r5 = await run_watchdog(sync_store, settings, notifier=notifier, now=t3 + timedelta(seconds=10))
    assert r5["status"] == "ok"
    assert r5["event"] == "recovered"
    assert r5["alert_triggered"] is True
    assert len(notifier.messages) == 4

    r6 = await run_watchdog(sync_store, settings, notifier=notifier, now=t3 + timedelta(seconds=70))
    assert r6["status"] == "ok"
    assert r6["event"] == "healthy"
    assert r6["alert_triggered"] is False
    assert len(notifier.messages) == 4


async def test_watchdog_telegram_disabled_by_default_and_unconfigured_guard(
    sync_store: SyncStore,
) -> None:
    now = datetime(2026, 12, 13, 12, 0, 0, tzinfo=timezone.utc)
    _seed_outbox_item(
        sync_store,
        event_key="k-disabled",
        item_id="module-01",
        created_at=now - timedelta(seconds=500),
    )

    # Even if TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID exist, disabled-by-default blocks delivery.
    settings_default = SyncSettings.from_env(
        {
            "DROPBOX_DB_PATH": ":memory:",
            "TELEGRAM_BOT_TOKEN": "123456789:ABCDEFghijklmnopqrstuvwxyz123456",
            "TELEGRAM_CHAT_ID": "-100111222",
        }
    )
    assert settings_default.watchdog_telegram_enabled is False
    assert settings_default.watchdog_telegram_configured is False

    notifier = FakeTelegramNotifier()
    r_disabled = await run_watchdog(sync_store, settings_default, notifier=notifier, now=now)
    assert r_disabled["status"] == "degraded"
    assert r_disabled["telegram"]["enabled"] is False
    assert r_disabled["telegram"]["status"] == "disabled"
    assert r_disabled["telegram"]["sent"] is False
    assert notifier.messages == []

    # Enabled without credentials degrades cleanly to status='unconfigured' without crashing.
    settings_unconfigured = SyncSettings.from_env(
        {
            "DROPBOX_DB_PATH": ":memory:",
            "DROPBOX_SYNC_WATCHDOG_TELEGRAM_ENABLED": "true",
        }
    )
    assert settings_unconfigured.watchdog_telegram_enabled is True
    assert settings_unconfigured.watchdog_telegram_configured is False
    r_unconf = await run_watchdog(
        sync_store,
        settings_unconfigured,
        notifier=notifier,
        alert_key="unconfigured_alert_test",
        now=now + timedelta(seconds=30),
    )
    assert r_unconf["telegram"]["enabled"] is True
    assert r_unconf["telegram"]["configured"] is False
    assert r_unconf["telegram"]["status"] == "unconfigured"
    assert r_unconf["telegram"]["sent"] is False
    assert notifier.messages == []


async def test_httpx_telegram_notifier_delivery_and_token_sanitization(
    sync_store: SyncStore,
    caplog: pytest.LogCaptureFixture,
) -> None:
    secret_token = "987654321:SecretTelegramTokenValue012345"
    chat_id = "-100777666555"
    captured: list[dict[str, Any]] = []

    def _handler(request: httpx.Request) -> httpx.Response:
        captured.append(
            {
                "url": str(request.url),
                "body": json.loads(request.content.decode("utf-8")),
            }
        )
        if len(captured) == 1:
            return httpx.Response(200, json={"ok": True, "result": {"message_id": 42}})
        if len(captured) == 2:
            return httpx.Response(502, json={"ok": False, "description": "Bad Gateway"})
        raise httpx.ConnectError(
            f"Failed request to https://api.telegram.org/bot{secret_token}/sendMessage"
        )

    transport = httpx.MockTransport(_handler)
    async with httpx.AsyncClient(transport=transport) as http_client:
        notifier = HttpxTelegramNotifier(
            bot_token=secret_token,
            chat_id=chat_id,
            http_client=http_client,
        )
        await notifier.send_message("<b>Test Watchdog Alert</b>")
        assert len(captured) == 1
        assert captured[0]["url"] == f"https://api.telegram.org/bot{secret_token}/sendMessage"
        assert captured[0]["body"]["chat_id"] == chat_id
        assert captured[0]["body"]["parse_mode"] == "HTML"

        # HTTP 502 error
        with pytest.raises(TelegramDeliveryError, match="status=502"):
            await notifier.send_message("retry-1")

        # Network error containing bot token must be scrubbed before raising and in watchdog output.
        now = datetime(2026, 12, 13, 12, 0, 0, tzinfo=timezone.utc)
        _seed_outbox_item(
            sync_store,
            event_key="k-net-err",
            item_id="module-01",
            created_at=now - timedelta(seconds=600),
        )
        settings = SyncSettings(
            dropbox_db_path=":memory:",
            watchdog_telegram_enabled=True,
            telegram_bot_token=secret_token,
            telegram_chat_id=chat_id,
        )
        with caplog.at_level(logging.ERROR, logger="dropbox_sync.watchdog"):
            report = await run_watchdog(sync_store, settings, notifier=notifier, now=now)

    assert report["telegram"]["status"] == "error"
    assert report["telegram"]["sent"] is False
    assert report["telegram"]["error"] is not None
    assert secret_token not in str(report)
    assert secret_token not in caplog.text

    # Because delivery failed, last_alert_at remained None so the next healthy/retry run retries!
    persisted = sync_store.get_watchdog_alert_state()
    assert persisted is not None
    assert persisted.last_alert_at is None


def test_cli_watchdog_command_and_fail_on_degraded_exit_codes(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    db_file = tmp_path / "cli_watchdog.sqlite3"
    env_file = tmp_path / "watchdog.env"
    env_file.write_text(
        f"DROPBOX_DB_PATH={db_file}\n"
        "DROPBOX_SYNC_OUTBOX_STUCK_SECONDS=60\n"
        "DROPBOX_SYNC_WATCHDOG_TELEGRAM_ENABLED=false\n",
        encoding="utf-8",
    )

    # Healthy database works with zero Dropbox credentials.
    rc_ok = cli.main(["--env-file", str(env_file), "watchdog", "--fail-on-degraded"])
    assert rc_ok == 0
    out_ok = json.loads(capsys.readouterr().out)
    assert out_ok["command"] == "watchdog"
    assert out_ok["status"] == "ok"

    # Seed degraded state (stuck pending outbox row).
    store = SyncStore(db_file)
    try:
        _seed_outbox_item(
            store,
            event_key="k-cli-stuck",
            item_id="module-02",
            created_at=datetime.now(timezone.utc) - timedelta(seconds=180),
        )
    finally:
        store.close()

    # Oneshot mode (without --fail-on-degraded) reports degraded JSON and exits 0.
    rc_oneshot = cli.main(["--env-file", str(env_file), "watchdog"])
    assert rc_oneshot == 0
    out_oneshot = json.loads(capsys.readouterr().out)
    assert out_oneshot["status"] == "degraded"
    assert out_oneshot["degraded_reasons"] == ["github_outbox_stuck_pending"]

    # Monitoring mode (--fail-on-degraded) exits 1 when degraded.
    rc_fail = cli.main(["--env-file", str(env_file), "watchdog", "--fail-on-degraded"])
    assert rc_fail == 1
    out_fail = json.loads(capsys.readouterr().out)
    assert out_fail["status"] == "degraded"
