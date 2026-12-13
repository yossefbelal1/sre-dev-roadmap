# Production Deployment Guide — `dropbox-sync` (Ubuntu 24.04 VPS, 2GB RAM)

Lightweight bare-host deployment using `systemd`, a Python virtual environment, SQLite WAL, and an HTTPS reverse proxy in front of `127.0.0.1:8090`. No Docker, Kubernetes, or external database is required.

> **Important Constraint (`--workers 1`)**: Milestone 1 enforces a single background `SyncWorker` per SQLite WAL database (`DROPBOX_DB_PATH`). Always run Uvicorn with `--workers 1`.

---

## 1. Required Credentials & Secrets

Prepare these values before provisioning `/etc/dropbox-sync/dropbox-sync.env` (do **not** commit real values):

| Variable | Source | Required For | Notes |
| --- | --- | --- | --- |
| `DROPBOX_APP_KEY` | Dropbox App Console -> Settings -> **App key** | OAuth2 refresh-token exchange (`/oauth2/token`) | Required with `DROPBOX_REFRESH_TOKEN` |
| `DROPBOX_APP_SECRET` | Dropbox App Console -> Settings -> **App secret** | Webhook HMAC-SHA256 verification (`X-Dropbox-Signature`) + OAuth2 refresh Basic Auth | Kept secret on VPS only |
| `DROPBOX_REFRESH_TOKEN` | Dropbox OAuth2 authorization code exchange (`token_access_type=offline`) | Automatic Access Token renewal (proactive before expiry & reactive on `401`) | Never expires on 4h timer; stored in VPS env (`0640`) |
| `DROPBOX_ACCESS_TOKEN` | *(Optional)* empty in OAuth refresh mode | Legacy static/bootstrap fallback only | Leave empty when `DROPBOX_REFRESH_TOKEN` is configured |
| `DROPBOX_REBASELINE_SECRET` | Generate locally: `openssl rand -hex 32` (>= 32 chars) | Authorizing CLI `dropbox-sync rebaseline` only | Stored in root/service env file; never exposed over HTTP |
| `DROPBOX_FOLDER_PREFIX` | Fixed config (`Documents/Progress Updates/`) | Strict scope enforcement | Default matches approved folder |
| `DROPBOX_DB_PATH` | VPS state path (`/var/lib/dropbox-sync/dropbox_sync.sqlite3`) | SQLite WAL persistence | Owned by `dropboxsync:dropboxsync` |
| `GITHUB_TOKEN` | Fine-grained GitHub PAT (`Actions: Read & Write`, `Contents: Read`) on `yossefbelal1/sre-dev-roadmap` | Outbox `workflow_dispatch` to `update-progress.yml` | Stored in VPS env file (`0640`); zero GitHub workflow polling |
| `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID` | BotFather + chat ID stored as **GitHub Repository Secrets** | Direct Telegram alerts from GitHub Actions (`update-progress.yml`) on success/failure | Not stored on VPS |

---

## 2. Dropbox App Console Setup

1. Open [Dropbox App Console](https://www.dropbox.com/developers/apps) -> select your app (or **Create app** -> **Scoped access**).
2. **Access type**: Select **Full Dropbox** if using the default path `/Documents/Progress Updates/`. (Choose *App folder* only if you explicitly adjust `DROPBOX_FOLDER_PREFIX` and folder layout to an app folder.)
3. **Permissions tab** (least privilege — grant read scopes only):
   - Check `files.metadata.read` (required by `/2/files/list_folder` and `/2/files/list_folder/continue`).
   - Check `files.content.read` (required by `/2/files/download`).
   - Do **not** grant file write scopes (`files.content.write`).
   - Click **Submit** before generating any access token so the scopes take effect.
4. **Settings tab**:
   - Copy **App secret** -> `DROPBOX_APP_SECRET`.
   - Under **Webhook URIs**, add your public HTTPS URL:
     `https://<your-domain>/webhooks/dropbox`
   - Note: Dropbox immediately sends a `GET https://<your-domain>/webhooks/dropbox?challenge=...` request and requires HTTP `200` echoing the exact challenge over **valid TLS/HTTPS** (HTTP or self-signed certs are rejected by Dropbox). Therefore, start the service and TLS reverse proxy **before** saving the Webhook URI in Dropbox.

---

## 3. Initial VPS Provisioning (Ubuntu 24.04)

Run as a sudo-enabled operator on the VPS:

```bash
# 1. Base packages
sudo apt-get update
sudo apt-get install -y python3 python3-venv python3-pip sqlite3 git

# 2. Dedicated unprivileged service user
sudo useradd --system --home-dir /nonexistent --shell /usr/sbin/nologin dropboxsync

# 3. Directories and ownership
sudo mkdir -p /opt/dropbox-sync /etc/dropbox-sync /var/lib/dropbox-sync
sudo chown -R dropboxsync:dropboxsync /var/lib/dropbox-sync
sudo chmod 0750 /var/lib/dropbox-sync
```

### Deploy Code & Production Venv

```bash
# Clone repo to a staging directory (or copy release archive)
sudo git clone --branch main --single-branch https://github.com/yossefbelal1/sre-dev-roadmap.git /opt/dropbox-sync/repo

# Create isolated Python virtual environment and install runtime-only dependencies
sudo python3 -m venv /opt/dropbox-sync/.venv
sudo /opt/dropbox-sync/.venv/bin/pip install --upgrade --no-cache-dir pip
sudo /opt/dropbox-sync/.venv/bin/pip install --no-cache-dir -r /opt/dropbox-sync/repo/services/dropbox-sync/deploy/requirements-prod.txt
sudo /opt/dropbox-sync/.venv/bin/pip install --no-cache-dir --no-deps /opt/dropbox-sync/repo/services/dropbox-sync

sudo chown -R root:dropboxsync /opt/dropbox-sync
sudo chmod -R a+rX /opt/dropbox-sync
```

### Configure Environment Secrets (`chmod 0640`, Without Pasting Secrets in Chat)

Use the interactive root-only helper on the VPS so secrets are read silently without terminal echo:

```bash
sudo /opt/dropbox-sync/repo/services/dropbox-sync/deploy/configure-secrets.sh
```

The script writes `/etc/dropbox-sync/dropbox-sync.env` with `0640` permissions (`root:dropboxsync`), auto-generates `DROPBOX_REBASELINE_SECRET` if absent, restarts `dropbox-sync.service`, checks `/healthz`, and runs `dropbox-sync preflight` (read-only verification of Dropbox folder access before touching any baseline).

### Install & Start `systemd` Unit

```bash
sudo cp /opt/dropbox-sync/repo/services/dropbox-sync/deploy/dropbox-sync.service /etc/systemd/system/dropbox-sync.service
sudo systemctl daemon-reload
sudo systemctl enable dropbox-sync.service
sudo systemctl start dropbox-sync.service
sudo systemctl status dropbox-sync.service --no-pager
```

---

## 4. Health Check & Baseline Initialization

### Local Health Check

```bash
curl -fsS http://127.0.0.1:8090/healthz
# Expected (200 OK when healthy, 503 Service Unavailable when degraded):
# {"status":"ok","baseline_initialized":false,"pending_jobs":0,"degraded_reasons":[],...}

curl -fsS "http://127.0.0.1:8090/webhooks/dropbox?challenge=health_probe_01"
# Expected: health_probe_01
```

### Watchdog Timer (`dropbox-sync-watchdog.timer`)

Install the optional periodic watchdog timer (Telegram operational alerting remains disabled unless `DROPBOX_SYNC_WATCHDOG_TELEGRAM_ENABLED=true` and `TELEGRAM_BOT_TOKEN` / `TELEGRAM_CHAT_ID` are set in `/etc/dropbox-sync/dropbox-sync.env`):

```bash
sudo cp /opt/dropbox-sync/repo/services/dropbox-sync/deploy/dropbox-sync-watchdog.service /etc/systemd/system/dropbox-sync-watchdog.service
sudo cp /opt/dropbox-sync/repo/services/dropbox-sync/deploy/dropbox-sync-watchdog.timer /etc/systemd/system/dropbox-sync-watchdog.timer
sudo systemctl daemon-reload
sudo systemctl enable --now dropbox-sync-watchdog.timer
```

### HTTPS Reverse Proxy Requirement (Before Enabling Dropbox Webhook)

Expose only `/webhooks/dropbox` (and optionally `/healthz` restricted to internal/monitoring IPs) over HTTPS via Caddy or Nginx forwarding to `http://127.0.0.1:8090`. Example minimal Nginx server block (with Certbot TLS):

```nginx
location /webhooks/dropbox {
    proxy_pass http://127.0.0.1:8090/webhooks/dropbox;
    proxy_set_header Host $host;
    proxy_set_header X-Forwarded-Proto $scheme;
    client_max_body_size 128k;
}
```

### Initialize Append-Only Baseline (Run Once Before Live Sync)

Before receiving live webhook traffic, verify preflight and initialize the idempotent baseline so existing files under `Documents/Progress Updates/` are recorded without raising tamper incidents or dispatching historical files to GitHub:

```bash
sudo /opt/dropbox-sync/repo/services/dropbox-sync/deploy/init-baseline-safe.sh
```

Verify `/healthz` reports `"baseline_initialized":true` and `github_outbox` contains `0` rows.

---

## 5. Upgrade & Rollback Procedure

### Safe Upgrade

```bash
# 1. Stop worker cleanly so no SQLite transaction is in flight
sudo systemctl stop dropbox-sync.service

# 2. Consistent SQLite online/offline snapshot before updating code
sudo -u dropboxsync sqlite3 /var/lib/dropbox-sync/dropbox_sync.sqlite3 ".backup '/var/lib/dropbox-sync/dropbox_sync.sqlite3.pre-upgrade.bak'"

# 3. Record rollback commit, pull new commit, reinstall package
cd /opt/dropbox-sync/repo
git rev-parse HEAD | sudo tee /var/lib/dropbox-sync/last-good-commit.txt
sudo git fetch origin main && sudo git checkout --detach origin/main
sudo /opt/dropbox-sync/.venv/bin/pip install --no-cache-dir -r /opt/dropbox-sync/repo/services/dropbox-sync/deploy/requirements-prod.txt
sudo /opt/dropbox-sync/.venv/bin/pip install --no-cache-dir --no-deps --force-reinstall /opt/dropbox-sync/repo/services/dropbox-sync

# 4. Start and verify
sudo systemctl start dropbox-sync.service
curl -fsS http://127.0.0.1:8090/healthz
```

### Rollback

```bash
sudo systemctl stop dropbox-sync.service

# Restore previous code revision
PREV_SHA=$(cat /var/lib/dropbox-sync/last-good-commit.txt)
cd /opt/dropbox-sync/repo && sudo git checkout --detach "$PREV_SHA"
sudo /opt/dropbox-sync/.venv/bin/pip install --no-cache-dir --no-deps --force-reinstall /opt/dropbox-sync/repo/services/dropbox-sync/

# Restore SQLite backup ONLY if a schema/data regression occurred
# sudo -u dropboxsync cp /var/lib/dropbox-sync/dropbox_sync.sqlite3.pre-upgrade.bak /var/lib/dropbox-sync/dropbox_sync.sqlite3

sudo systemctl start dropbox-sync.service
sudo journalctl -u dropbox-sync.service -n 50 --no-pager
```

---

## 6. Implemented E2E Integration

Implemented and active on `main`:
1. **Dropbox OAuth2 Refresh Token Lifecycle (`dropbox_client.py`)**: Uses `DROPBOX_APP_KEY`, `DROPBOX_APP_SECRET`, and `DROPBOX_REFRESH_TOKEN` against `/oauth2/token` (`grant_type=refresh_token`) with an `asyncio.Lock` to renew short-lived access tokens automatically before expiry and on `401`, surviving service restarts with empty `DROPBOX_ACCESS_TOKEN`.
2. **Transactional Outbox (`github_outbox`)**: Accepted `progress_update` events atomically enqueue into `github_outbox` (`event_key` unique) and dispatch `workflow_dispatch` to `.github/workflows/update-progress.yml` via `GITHUB_TOKEN` without workflow polling on the VPS.
3. **Strict `Completed` Validation Alignment**: `validator.py` and `scripts/update_progress.py` both require `evidence_url` (`https://`) and explicit `confirm_completed: true` when `status == "Completed"` (non-`Completed` statuses keep `evidence_url` optional).
4. **Telegram Notifications (`scripts/notify_telegram.py`)**: Triggered directly in GitHub Actions (`if: always()`) on both workflow success and failure using GitHub Repository Secrets (`TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`).
