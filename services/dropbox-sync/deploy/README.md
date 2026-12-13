# `dropbox-sync` Deployment Artifacts

See [`DEPLOYMENT.md`](DEPLOYMENT.md) for the full Ubuntu 24.04 VPS setup, OAuth2 refresh-token provisioning, upgrade, and rollback guide.

## Units & Templates

- `dropbox-sync.service`: Main single-worker FastAPI + SQLite WAL systemd service (`127.0.0.1:8090`, `--workers 1`).
- `dropbox-sync-watchdog.service`: Oneshot watchdog unit running `dropbox-sync watchdog` against `DROPBOX_DB_PATH` with alert deduplication/cooldown persisted in SQLite (`watchdog_alert_state`).
- `dropbox-sync-watchdog.timer`: Systemd timer triggering `dropbox-sync-watchdog.service` every 5 minutes (`OnUnitActiveSec=5min`).
- `.env.example`: Environment template with placeholder values only (copy to `/etc/dropbox-sync/dropbox-sync.env`, permissions `0640` `root:dropboxsync`).

## Watchdog Configuration (Disabled Telegram by Default)

Watchdog operational Telegram alerting is **disabled by default**:

- `DROPBOX_SYNC_OUTBOX_STUCK_SECONDS=300` — Age threshold (seconds) before a `pending` `github_outbox` row is flagged as stuck.
- `DROPBOX_SYNC_WATCHDOG_COOLDOWN_SECONDS=900` — Minimum interval (seconds) between duplicate reminder alerts for an unchanged degraded fingerprint. New/changed incidents and recovery events alert immediately.
- `DROPBOX_SYNC_INCIDENT_RECENT_SECONDS=86400` — Lookback window (seconds) for `integrity_incidents.recent`.
- `DROPBOX_SYNC_WATCHDOG_TELEGRAM_ENABLED=false` — Must be explicitly set to `true` alongside `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` to send Telegram operational alerts.

### Installing the Watchdog Timer on the Host

```bash
sudo cp /opt/dropbox-sync/repo/services/dropbox-sync/deploy/dropbox-sync-watchdog.service /etc/systemd/system/dropbox-sync-watchdog.service
sudo cp /opt/dropbox-sync/repo/services/dropbox-sync/deploy/dropbox-sync-watchdog.timer /etc/systemd/system/dropbox-sync-watchdog.timer
sudo systemctl daemon-reload
sudo systemctl enable --now dropbox-sync-watchdog.timer
sudo systemctl list-timers dropbox-sync-watchdog.timer --no-pager
```

### Manual Watchdog & Health Probe

```bash
# JSON health summary (exits 0 in oneshot mode; add --fail-on-degraded to exit 1 when degraded)
sudo -u dropboxsync /opt/dropbox-sync/.venv/bin/dropbox-sync --env-file /etc/dropbox-sync/dropbox-sync.env watchdog

# HTTP health check (returns 200 when status=="ok", 503 when status=="degraded" or DB unavailable)
curl -fsS http://127.0.0.1:8090/healthz
```
