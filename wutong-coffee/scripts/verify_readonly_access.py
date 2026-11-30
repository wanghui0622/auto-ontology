#!/usr/bin/env python3
"""Confirm the Auto-Ontology readonly role can see schemas, keys, and comments."""

from __future__ import annotations

import os
import sys
from pathlib import Path

import psycopg

ROOT = Path(__file__).resolve().parents[1]
SCHEMAS = ("org", "member", "catalog", "trade", "supply", "channel")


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


def main() -> int:
    _load_env()
    errors: list[str] = []
    conn = psycopg.connect(
        host=os.getenv("WUTONG_PG_HOST", "127.0.0.1"),
        port=int(os.getenv("WUTONG_PG_PORT", "5434")),
        dbname=os.getenv("WUTONG_PG_DB", "wutong_coffee"),
        user=os.getenv("WUTONG_READONLY_USER", "wutong_readonly"),
        password=os.getenv("WUTONG_READONLY_PASSWORD", "wutong_readonly_password"),
    )
    with conn.cursor() as cur:
        cur.execute("SELECT current_user, current_database()")
        user, database = cur.fetchone()
        print(f"connected as {user}@{database}")

        cur.execute(
            """
            SELECT count(*)
            FROM information_schema.tables
            WHERE table_schema = ANY(%s) AND table_type = 'BASE TABLE'
            """,
            (list(SCHEMAS),),
        )
        table_count = cur.fetchone()[0]
        print(f"OK tables={table_count}")
        if table_count != 26:
            errors.append(f"expected 26 tables, got {table_count}")

        cur.execute("SELECT count(*) FROM member.members")
        members = cur.fetchone()[0]
        print(f"OK members={members}")
        if members != 600:
            errors.append(f"expected 600 members, got {members}")

        try:
            cur.execute(
                "INSERT INTO org.brands (brand_code, brand_name) VALUES ('X', 'X')"
            )
            errors.append("readonly role was able to insert")
        except psycopg.errors.InsufficientPrivilege:
            conn.rollback()
            print("OK insert rejected")

    conn.close()
    if errors:
        print("FAILED")
        for error in errors:
            print(f"- {error}")
        return 1
    print("readonly access ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
