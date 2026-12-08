#!/bin/sh
set -eu

export PORT="${PORT:-8080}"
export DATA_DIR="${RAILWAY_VOLUME_MOUNT_PATH:-${DATA_DIR:-/tmp/p-x-data}}"
mkdir -p "$DATA_DIR" /etc/xray

# The exact same UUID is used by Xray and the panel's generated VLESS link.
export CLIENT_UUID="$(cd /app && python3 -c 'from runtime import get_or_create_uuid; print(get_or_create_uuid())')"
python3 /app/render_xray_config.py

exec /usr/bin/supervisord -n -c /etc/supervisor/supervisord.conf
