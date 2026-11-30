#!/usr/bin/env python3
"""Load the generated Wutong Coffee dataset (TRUNCATE + COPY)."""

from __future__ import annotations

import os
import sys
import time
from pathlib import Path

import psycopg

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from wutong_coffee.generate import build_dataset, summarize  # noqa: E402

TABLES: list[tuple[str, list[str]]] = [
    ("org.brands", ["brand_id", "brand_code", "brand_name", "created_at"]),
    ("org.cities", ["city_id", "city_code", "city_name", "province", "created_at"]),
    ("org.stores", [
        "store_id", "brand_id", "city_id", "store_code", "store_name",
        "opened_on", "status", "created_at",
    ]),
    ("org.employees", [
        "employee_id", "store_id", "employee_code", "employee_name",
        "role_name", "status", "hired_on", "created_at",
    ]),
    ("org.shifts", [
        "shift_id", "store_id", "employee_id", "shift_date",
        "started_at", "ended_at", "created_at",
    ]),
    ("member.member_tiers", [
        "tier_id", "tier_code", "tier_name", "rank_no", "min_paid_cny", "created_at",
    ]),
    ("member.members", [
        "member_id", "tier_id", "home_store_id", "mobile_phone", "nickname",
        "registered_at", "status", "created_at",
    ]),
    ("catalog.ingredients", [
        "ingredient_id", "ingredient_code", "ingredient_name", "unit_name",
        "unit_cost_cny", "created_at",
    ]),
    ("catalog.drinks", [
        "drink_id", "drink_code", "drink_name", "base_price_cny", "status", "created_at",
    ]),
    ("catalog.drink_specs", [
        "spec_id", "drink_id", "spec_code", "spec_name", "price_delta_cny", "created_at",
    ]),
    ("catalog.recipes", [
        "recipe_id", "drink_id", "ingredient_id", "quantity", "created_at",
    ]),
    ("channel.delivery_platforms", [
        "platform_id", "platform_code", "platform_name", "commission_rate", "created_at",
    ]),
    ("channel.platform_stores", [
        "platform_store_id", "platform_id", "store_id", "external_store_code",
        "status", "created_at",
    ]),
    ("trade.orders", [
        "order_id", "order_no", "member_id", "store_id", "platform_store_id",
        "channel", "status", "list_amount", "discount_amount", "paid_amount",
        "price_currency", "ordered_at", "created_at",
    ]),
    ("trade.order_items", [
        "order_item_id", "order_id", "drink_id", "spec_id", "quantity",
        "list_unit_price", "list_amount", "ingredient_cost_cny", "created_at",
    ]),
    ("trade.payments", [
        "payment_id", "order_id", "method", "paid_amount", "paid_at", "created_at",
    ]),
    ("trade.refunds", [
        "refund_id", "order_id", "payment_id", "refund_amount", "reason_code",
        "refunded_at", "created_at",
    ]),
    ("member.stored_value_accounts", [
        "account_id", "member_id", "balance", "principal_balance",
        "bonus_balance", "created_at",
    ]),
    ("member.stored_value_ledgers", [
        "ledger_id", "account_id", "member_id", "order_id", "entry_type",
        "amount", "principal_amount", "bonus_amount", "occurred_at", "created_at",
    ]),
    ("member.point_ledgers", [
        "point_ledger_id", "member_id", "order_id", "points_delta",
        "reason_code", "occurred_at", "created_at",
    ]),
    ("member.coupons", [
        "coupon_id", "member_id", "coupon_code", "face_value_cny", "status",
        "used_order_id", "issued_at", "used_at", "created_at",
    ]),
    ("supply.purchase_orders", [
        "purchase_order_id", "store_id", "po_no", "ordered_at", "status",
        "total_cost_cny", "created_at",
    ]),
    ("supply.purchase_order_items", [
        "po_item_id", "purchase_order_id", "ingredient_id", "quantity",
        "unit_cost_cny", "line_cost_cny", "created_at",
    ]),
    ("supply.stock_wastes", [
        "waste_id", "store_id", "ingredient_id", "quantity", "waste_reason",
        "wasted_at", "created_at",
    ]),
    ("supply.store_inventories", [
        "inventory_id", "store_id", "ingredient_id", "quantity_on_hand", "created_at",
    ]),
    ("channel.platform_settlements", [
        "settlement_id", "platform_store_id", "period_month", "gross_amount",
        "commission_amount", "net_amount", "created_at",
    ]),
]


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


def main() -> None:
    _load_env()
    started = time.monotonic()
    dataset = build_dataset()
    print("generated", " ".join(f"{key}={value}" for key, value in summarize(dataset).items()))
    conn = psycopg.connect(
        host=os.getenv("WUTONG_PG_HOST", "127.0.0.1"),
        port=int(os.getenv("WUTONG_PG_PORT", "5434")),
        dbname=os.getenv("WUTONG_PG_DB", "wutong_coffee"),
        user=os.getenv("WUTONG_PG_USER", "wutong"),
        password=os.getenv("WUTONG_PG_PASSWORD", "wutong_dev_password"),
    )
    conn.execute(
        "TRUNCATE "
        + ", ".join(name for name, _columns in TABLES)
        + " RESTART IDENTITY CASCADE"
    )
    with conn.cursor() as cur:
        for name, columns in TABLES:
            records = dataset[name]
            sql = f"COPY {name} ({', '.join(columns)}) FROM STDIN"
            with cur.copy(sql) as copy:
                for record in records:
                    copy.write_row(tuple(record[column] for column in columns))
            print(f"loaded {name} rows={len(records)}")
    conn.commit()
    conn.close()
    print(f"seeded in {time.monotonic() - started:.1f}s")


if __name__ == "__main__":
    main()
