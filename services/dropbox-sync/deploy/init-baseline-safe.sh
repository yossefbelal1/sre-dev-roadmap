#!/usr/bin/env bash
# Safely verify Dropbox preflight, initialize append-only baseline, and confirm
# zero historical records were queued to GitHub outbox.
set -euo pipefail

if [ "$(id -u)" -ne 0 ]; then
  echo "Error: Run as root (sudo $0)." >&2
  exit 1
fi

ENV_FILE="/etc/dropbox-sync/dropbox-sync.env"
DB_FILE="/var/lib/dropbox-sync/dropbox_sync.sqlite3"
CLI_BIN="/opt/dropbox-sync/.venv/bin/dropbox-sync"
AUTO_YES="false"

if [ "${1:-}" = "--yes" ]; then
  AUTO_YES="true"
fi

echo "1) Running read-only Dropbox preflight..."
su -s /bin/bash dropboxsync -c "set -a && source '$ENV_FILE' && set +a && '$CLI_BIN' preflight"

if [ "$AUTO_YES" != "true" ]; then
  read -r -p "Proceed with idempotent baseline initialization? Historical files will NOT be dispatched to GitHub [y/N]: " REPLY
  case "$REPLY" in
    [yY]|[yY][eE][sS]) ;;
    *) echo "Aborted."; exit 1 ;;
  esac
fi

echo "2) Initializing append-only baseline..."
su -s /bin/bash dropboxsync -c "set -a && source '$ENV_FILE' && set +a && '$CLI_BIN' init-baseline"

echo "3) Verifying zero historical records in github_outbox..."
OUTBOX_CNT="$(sqlite3 "$DB_FILE" "SELECT COUNT(*) FROM github_outbox;")"
echo "github_outbox_rows=$OUTBOX_CNT"
if [ "$OUTBOX_CNT" != "0" ]; then
  echo "Error: Expected 0 github_outbox rows after init-baseline, got $OUTBOX_CNT." >&2
  exit 1
fi

systemctl restart dropbox-sync.service
sleep 1
curl -fsS http://127.0.0.1:8090/healthz
echo ""
