from __future__ import annotations

import fcntl
import os
import re
import tempfile
import uuid
from pathlib import Path

_UUID_RE = re.compile(
    r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[1-8][0-9a-fA-F]{3}-[89abAB][0-9a-fA-F]{3}-[0-9a-fA-F]{12}$"
)


def _data_dir() -> Path:
    return Path(os.getenv("DATA_DIR") or os.getenv("RAILWAY_VOLUME_MOUNT_PATH") or "/tmp/p-x-data")


def _validate(value: str) -> str:
    value = value.strip()
    if not _UUID_RE.fullmatch(value):
        raise ValueError("CLIENT_UUID must be a valid UUID.")
    return str(uuid.UUID(value))


def get_or_create_uuid() -> str:
    """Use an explicit UUID or create/read one under the configured data directory."""
    configured = os.getenv("CLIENT_UUID", "").strip()
    if configured:
        return _validate(configured)

    directory = _data_dir()
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / "client_uuid"
    lock_path = directory / ".client_uuid.lock"
    with lock_path.open("a+") as lock_file:
        fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX)
        if path.exists():
            return _validate(path.read_text(encoding="utf-8"))
        value = str(uuid.uuid4())
        fd, temp_name = tempfile.mkstemp(prefix=".client_uuid.", dir=directory, text=True)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as output:
                output.write(value + "\n")
                output.flush()
                os.fsync(output.fileno())
            os.chmod(temp_name, 0o600)
            os.replace(temp_name, path)
        finally:
            if os.path.exists(temp_name):
                os.unlink(temp_name)
        return value
