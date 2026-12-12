#!/usr/bin/env bash
# Secure root-only OAuth2 authorization code exchange for dropbox-sync.
# Prompts silently inside Python (never passes secrets in shell args/history),
# saves refresh token atomically into /etc/dropbox-sync/dropbox-sync.env,
# restarts dropbox-sync.service, and runs read-only preflight ONLY (no baseline).
set -euo pipefail
export HISTFILE=/dev/null

if [ "$(id -u)" -ne 0 ]; then
  echo "Error: Run as root (sudo $0)." >&2
  exit 1
fi

ENV_FILE="/etc/dropbox-sync/dropbox-sync.env"
ENV_DIR="/etc/dropbox-sync"
SERVICE_NAME="dropbox-sync.service"
VENV_PY="/opt/dropbox-sync/.venv/bin/python"
CLI_BIN="/opt/dropbox-sync/.venv/bin/dropbox-sync"

mkdir -p "$ENV_DIR"
chown root:dropboxsync "$ENV_DIR"
chmod 0750 "$ENV_DIR"

echo "Starting hidden Dropbox OAuth2 authorization code exchange..."
"$VENV_PY" -m dropbox_sync.oauth_exchange --env-file "$ENV_FILE"

chown root:dropboxsync "$ENV_FILE"
chmod 0640 "$ENV_FILE"

echo "Restarting $SERVICE_NAME..."
systemctl restart "$SERVICE_NAME"
sleep 1
systemctl is-active "$SERVICE_NAME"
curl -fsS http://127.0.0.1:8090/healthz
echo ""

echo "Running read-only Dropbox preflight (baseline will NOT be initialized)..."
su -s /bin/bash dropboxsync -c "set -a && source '$ENV_FILE' && set +a && '$CLI_BIN' preflight"
