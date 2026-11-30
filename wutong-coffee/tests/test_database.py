"""Schema, invariants, and frozen gold metrics for the seeded database."""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

from tests.conftest import connect

ROOT = Path(__file__).resolve().parents[1]
SCHEMAS = ("org", "member", "catalog", "trade", "supply", "channel")
RECOGNIZED = ("paid", "completed", "partial_refunded")


def _workload() -> dict[str, str]:
    text = (ROOT / "sql" / "analytics-workload.sql").read_text()
    chunks = {}
    name = None
    lines: list[str] = []
    for line in text.splitlines():
        if line.startswith("-- Q"):
            if name is not None:
                chunks[name] = "\n".join(lines).strip().rstrip(";")
            name = line.split()[2]
            lines = []
        elif name is not None and not line.startswith("--"):
            lines.append(line)
    if name is not None:
        chunks[name] = "\n".join(lines).strip().rstrip(";")
    return chunks


def test_catalog_shape(db) -> None:
    schemas = [
        row[0]
        for row in db.execute(
            """
            SELECT nspname FROM pg_namespace
            WHERE nspname = ANY(%s) ORDER BY 1
            """,
            (list(SCHEMAS),),
        ).fetchall()
    ]
    assert schemas == sorted(SCHEMAS)

    table_count = db.execute(
        """
        SELECT count(*) FROM information_schema.tables
        WHERE table_schema = ANY(%s) AND table_type = 'BASE TABLE'
        """,
        (list(SCHEMAS),),
    ).fetchone()[0]
    assert table_count == 26

    uncommented = db.execute(
        """
        SELECT n.nspname || '.' || c.relname
        FROM pg_class c
        JOIN pg_namespace n ON n.oid = c.relnamespace
        WHERE n.nspname = ANY(%s)
          AND c.relkind = 'r'
          AND obj_description(c.oid, 'pg_class') IS NULL
        """,
        (list(SCHEMAS),),
    ).fetchall()
    assert uncommented == []

    foreign_keys = db.execute(
        """
        SELECT count(*) FROM pg_constraint
        WHERE contype = 'f'
          AND connamespace IN (
            SELECT oid FROM pg_namespace WHERE nspname = ANY(%s)
          )
        """,
        (list(SCHEMAS),),
    ).fetchone()[0]
    assert foreign_keys == 37


def test_population_and_reserved_phones(db) -> None:
    assert db.execute("SELECT count(*) FROM org.stores").fetchone()[0] == 12
    assert db.execute("SELECT count(*) FROM member.members").fetchone()[0] == 600
    phones = [
        row[0]
        for row in db.execute(
            """
            SELECT mobile_phone FROM member.members
            WHERE mobile_phone BETWEEN '+8613900000001' AND '+8613900000080'
            ORDER BY mobile_phone
            """
        ).fetchall()
    ]
    assert phones[0] == "+8613900000001"
    assert phones[-1] == "+8613900000080"
    assert len(phones) == 80


def test_money_identities(db) -> None:
    broken_orders = db.execute(
        """
        SELECT count(*) FROM trade.orders o
        WHERE o.list_amount <> (
          SELECT COALESCE(SUM(i.list_amount), 0)
          FROM trade.order_items i WHERE i.order_id = o.order_id
        )
        """
    ).fetchone()[0]
    assert broken_orders == 0

    broken_accounts = db.execute(
        """
        SELECT count(*) FROM (
          SELECT a.account_id
          FROM member.stored_value_accounts a
          LEFT JOIN member.stored_value_ledgers l ON l.account_id = a.account_id
          GROUP BY a.account_id, a.balance, a.principal_balance, a.bonus_balance
          HAVING a.balance <> COALESCE(SUM(l.amount), 0)
              OR a.principal_balance <> COALESCE(SUM(l.principal_amount), 0)
              OR a.bonus_balance <> COALESCE(SUM(l.bonus_amount), 0)
        ) bad
        """
    ).fetchone()[0]
    assert broken_accounts == 0

    broken_inventory = db.execute(
        """
        WITH consumed AS (
          SELECT o.store_id, r.ingredient_id,
                 SUM(r.quantity * i.quantity) AS quantity
          FROM trade.order_items i
          JOIN trade.orders o ON o.order_id = i.order_id
          JOIN catalog.recipes r ON r.drink_id = i.drink_id
          WHERE o.status <> 'cancelled'
          GROUP BY o.store_id, r.ingredient_id
        ),
        purchased AS (
          SELECT po.store_id, poi.ingredient_id, SUM(poi.quantity) AS quantity
          FROM supply.purchase_order_items poi
          JOIN supply.purchase_orders po ON po.purchase_order_id = poi.purchase_order_id
          GROUP BY po.store_id, poi.ingredient_id
        ),
        wasted AS (
          SELECT store_id, ingredient_id, SUM(quantity) AS quantity
          FROM supply.stock_wastes
          GROUP BY store_id, ingredient_id
        )
        SELECT count(*) FROM supply.store_inventories inv
        LEFT JOIN consumed c
          ON c.store_id = inv.store_id AND c.ingredient_id = inv.ingredient_id
        LEFT JOIN purchased p
          ON p.store_id = inv.store_id AND p.ingredient_id = inv.ingredient_id
        LEFT JOIN wasted w
          ON w.store_id = inv.store_id AND w.ingredient_id = inv.ingredient_id
        WHERE inv.quantity_on_hand <>
              COALESCE(p.quantity, 0) - COALESCE(c.quantity, 0) - COALESCE(w.quantity, 0)
        """
    ).fetchone()[0]
    assert broken_inventory == 0


def test_readonly_cannot_write() -> None:
    try:
        conn = connect(readonly=True)
    except Exception as exc:  # noqa: BLE001
        pytest.skip(f"database unavailable: {exc}")
    with pytest.raises(Exception):
        conn.execute(
            "INSERT INTO org.brands (brand_code, brand_name) VALUES ('NOPE', 'NOPE')"
        )
        conn.commit()
    conn.close()


def test_gold_metrics(db) -> None:
    queries = _workload()
    assert _scalar(db, queries["dine_in_cash"]) == Decimal("88000.00")
    assert _scalar(db, queries["cash_receipts"]) == Decimal("165585.00")
    assert _scalar(db, queries["stored_value_payments"]) == Decimal("20360.00")
    assert _scalar(db, queries["delivery_paid"]) == Decimal("48746.00")
    assert _scalar(db, queries["settlement_net"]) == Decimal("41262.77")

    gross = db.execute(
        "SELECT COALESCE(SUM(gross_amount), 0) FROM channel.platform_settlements"
    ).fetchone()[0]
    assert gross == Decimal("48746.00")
    assert _scalar(db, queries["delivery_paid"]) != _scalar(db, queries["settlement_net"])

    top_store, top_amount = db.execute(queries["store_cash"]).fetchone()
    assert top_store == "梧桐咖啡·杭州余杭店"
    assert top_amount == Decimal("18070.00")

    tickets = dict(db.execute(queries["tier_ticket"]).fetchall())
    assert tickets == {
        "guest": Decimal("33.16"),
        "silver": Decimal("58.67"),
        "gold": Decimal("79.19"),
        "black": Decimal("77.30"),
    }


def _scalar(db, sql: str) -> Decimal:
    return db.execute(sql).fetchone()[0]
