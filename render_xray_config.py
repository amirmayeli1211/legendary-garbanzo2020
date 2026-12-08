from __future__ import annotations

import json
import os
from pathlib import Path

from runtime import get_or_create_uuid


config = {
    "log": {"loglevel": "warning"},
    "inbounds": [
        {
            "listen": "127.0.0.1",
            "port": 10000,
            "protocol": "vless",
            "settings": {
                "clients": [{"id": get_or_create_uuid()}],
                "decryption": "none",
            },
            "streamSettings": {
                "network": "ws",
                "security": "none",
                "wsSettings": {"path": "/ws"},
            },
        }
    ],
    "outbounds": [{"protocol": "freedom", "tag": "direct"}],
}

output_path = Path(os.getenv("XRAY_CONFIG_PATH", "/etc/xray/config.json"))
output_path.parent.mkdir(parents=True, exist_ok=True)
temp_path = output_path.with_suffix(".json.tmp")
temp_path.write_text(json.dumps(config, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
os.chmod(temp_path, 0o600)
temp_path.replace(output_path)
print(f"Wrote Xray inbound config to {output_path}")
