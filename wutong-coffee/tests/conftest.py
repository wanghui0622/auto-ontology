"""Database fixture for Wutong Coffee integration checks."""

from __future__ import annotations

import os
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _load_env() -> None:
    env_path = ROOT / ".env"
    if not env_path.exists():
        return
    for line in env_path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip())


_load_env()


def connect(*, readonly: bool = False):
    import psycopg
    if readonly:
        user = os.getenv("WUTONG_READONLY_USER", "wutong_readonly")
        password = os.getenv("WUTONG_READONLY_PASSWORD", "wutong_readonly_password")
    else:
        user = os.getenv("WUTONG_PG_USER", "wutong")
        password = os.getenv("WUTONG_PG_PASSWORD", "wutong_dev_password")
    return psycopg.connect(
        host=os.getenv("WUTONG_PG_HOST", "127.0.0.1"),
        port=int(os.getenv("WUTONG_PG_PORT", "5434")),
        dbname=os.getenv("WUTONG_PG_DB", "wutong_coffee"),
        user=user,
        password=password,
    )


@pytest.fixture(scope="module")
def db():
    try:
        conn = connect()
        conn.execute("SELECT 1")
    except Exception as exc:  # noqa: BLE001
        pytest.skip(f"database unavailable: {exc}")
    yield conn
    conn.close()
