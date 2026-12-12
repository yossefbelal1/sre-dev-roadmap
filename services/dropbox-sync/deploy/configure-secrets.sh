#!/usr/bin/env bash
# Interactive root-only credential entry for /etc/dropbox-sync/dropbox-sync.env.
# Prompts silently (no terminal echo) so secrets never appear in shell history,
# logs, chat prompts, or git commits.
set -euo pipefail
export HISTFILE=/dev/null

if [ "$(id -u)" -ne 0 ]; then
  echo "Error: Run as root (sudo $0)." >&2
  exit 1
fi

ENV_FILE="/etc/dropbox-sync/dropbox-sync.env"
ENV_DIR="/etc/dropbox-sync"
SERVICE_NAME="dropbox-sync.service"
CLI_BIN="/opt/dropbox-sync/.venv/bin/dropbox-sync"

mkdir -p "$ENV_DIR"
chown root:dropboxsync "$ENV_DIR"
chmod 0750 "$ENV_DIR"

EXISTING_REBASELINE_SECRET=""
if [ -f "$ENV_FILE" ]; then
  EXISTING_REBASELINE_SECRET="$(awk -F= '/^DROPBOX_REBASELINE_SECRET=/{print substr($0, index($0,$2))}' "$ENV_FILE" | tail -n1 || true)"
fi

read -r -s -p "Enter DROPBOX_APP_KEY (input hidden): " INPUT_DBX_KEY
echo ""
read -r -s -p "Enter DROPBOX_APP_SECRET (input hidden): " INPUT_DBX_SECRET
echo ""
read -r -s -p "Enter DROPBOX_REFRESH_TOKEN (input hidden): " INPUT_DBX_REFRESH
echo ""
read -r -s -p "Enter GITHUB_TOKEN (fine-grained PAT for yossefbelal1/sre-dev-roadmap, input hidden): " INPUT_GH_TOKEN
echo ""

if [ -z "$INPUT_DBX_KEY" ] || [ -z "$INPUT_DBX_SECRET" ] || [ -z "$INPUT_DBX_REFRESH" ] || [ -z "$INPUT_GH_TOKEN" ]; then
  echo "Error: DROPBOX_APP_KEY, DROPBOX_APP_SECRET, DROPBOX_REFRESH_TOKEN, and GITHUB_TOKEN are all required." >&2
  exit 1
fi

if [ -n "$EXISTING_REBASELINE_SECRET" ] && [ "${#EXISTING_REBASELINE_SECRET}" -ge 32 ]; then
  REBASELINE_SECRET="$EXISTING_REBASELINE_SECRET"
else
  REBASELINE_SECRET="$(openssl rand -hex 32)"
fi

umask 0177
TMP_FILE="$(mktemp "${ENV_DIR}/.dropbox-sync.env.XXXXXX")"
{
  printf '# Managed root-only configuration for dropbox-sync (port 8090)\n'
  printf '# Permissions: root:dropboxsync 0640\n'
  printf 'DROPBOX_APP_KEY=%s\n' "$INPUT_DBX_KEY"
  printf 'DROPBOX_APP_SECRET=%s\n' "$INPUT_DBX_SECRET"
  printf 'DROPBOX_REFRESH_TOKEN=%s\n' "$INPUT_DBX_REFRESH"
  printf 'DROPBOX_ACCESS_TOKEN=\n'
  printf 'DROPBOX_FOLDER_PREFIX=Documents/Progress Updates/\n'
  printf 'DROPBOX_DB_PATH=/var/lib/dropbox-sync/dropbox_sync.sqlite3\n'
  printf 'DROPBOX_WEBHOOK_MAX_BYTES=65536\n'
  printf 'DROPBOX_WORKER_POLL_SECONDS=5.0\n'
  printf 'DROPBOX_REBASELINE_SECRET=%s\n' "$REBASELINE_SECRET"
  printf 'MAX_MARKDOWN_BYTES=65536\n'
  printf 'LOG_LEVEL=INFO\n'
  printf 'GITHUB_TOKEN=%s\n' "$INPUT_GH_TOKEN"
  printf 'GITHUB_REPOSITORY=yossefbelal1/sre-dev-roadmap\n'
  printf 'GITHUB_WORKFLOW_ID=update-progress.yml\n'
  printf 'GITHUB_WORKFLOW_REF=main\n'
} > "$TMP_FILE"

chown root:dropboxsync "$TMP_FILE"
chmod 0640 "$TMP_FILE"
mv -f "$TMP_FILE" "$ENV_FILE"

unset INPUT_DBX_KEY INPUT_DBX_SECRET INPUT_DBX_REFRESH INPUT_GH_TOKEN REBASELINE_SECRET EXISTING_REBASELINE_SECRET

systemctl restart "$SERVICE_NAME"
sleep 1
systemctl is-active "$SERVICE_NAME"
curl -fsS http://127.0.0.1:8090/healthz
echo ""
echo "Running read-only Dropbox OAuth + folder preflight verification..."
su -s /bin/bash dropboxsync -c "set -a && source '$ENV_FILE' && set +a && '$CLI_BIN' preflight"
