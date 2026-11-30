"""Deterministic Wutong Coffee dataset.

One random stream, seed 20251124. Reordering loops changes every later row.
"""

from __future__ import annotations

import random
import uuid
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal

from wutong_coffee.pricing import (
    RESERVED_PHONE_COUNT,
    format_mobile,
    order_paid_amount,
    settlement_amounts,
)

NS = uuid.UUID("c0ffee00-1111-4111-8111-000000000001")
SEED = 20251124
UTC = timezone.utc
WINDOW_START = datetime(2025, 11, 22, tzinfo=UTC)
WINDOW_END = datetime(2026, 11, 22, tzinfo=UTC)
MONEY = Decimal("0.01")
QTY = Decimal("0.001")
MEMBER_COUNT = 600
STORED_VALUE_MEMBERS = 180
TOPUP_PRINCIPAL = Decimal("500.00")
TOPUP_BONUS = Decimal("50.00")
RECOGNIZED = frozenset({"paid", "completed", "partial_refunded"})

CREATED = datetime(2025, 11, 1, tzinfo=UTC)

NICKNAMES = (
    "阿棠", "小林", "南风", "迟迟", "山谷", "白露", "江晚", "青禾",
    "木子", "星河", "晚舟", "知夏", "北岛", "清和", "拾光", "薄荷",
    "半夏", "听澜", "予安", "初雪", "望舒", "简宁", "秋池", "言蹊",
)


def uid(key: str) -> uuid.UUID:
    return uuid.uuid5(NS, key)


def money(value: Decimal | int | str) -> Decimal:
    return Decimal(value).quantize(MONEY)


def month_starts() -> list[date]:
    months: list[date] = []
    year, month = 2025, 11
    while (year, month) <= (2026, 11):
        months.append(date(year, month, 1))
        month += 1
        if month == 13:
            month = 1
            year += 1
    return months


def weighted(rng: random.Random, pairs: list[tuple[float, str]]) -> str:
    mark = rng.random() * sum(weight for weight, _ in pairs)
    upto = 0.0
    for weight, value in pairs:
        upto += weight
        if mark <= upto:
            return value
    return pairs[-1][1]


def build_dataset() -> dict[str, list[dict]]:
    rng = random.Random(SEED)
    months = month_starts()

    brands = [{
        "brand_id": uid("brand:wutong"),
        "brand_code": "WUTONG",
        "brand_name": "梧桐咖啡",
        "created_at": CREATED,
    }]
    city_rows = [
        ("shanghai", "上海", "上海"),
        ("hangzhou", "杭州", "浙江"),
        ("nanjing", "南京", "江苏"),
        ("suzhou", "苏州", "江苏"),
    ]
    cities = [
        {
            "city_id": uid(f"city:{code}"),
            "city_code": code,
            "city_name": name,
            "province": province,
            "created_at": CREATED,
        }
        for code, name, province in city_rows
    ]
    store_plan = [
        ("shanghai", "jingan", "静安店"),
        ("shanghai", "xuhui", "徐汇店"),
        ("shanghai", "pudong", "浦东店"),
        ("hangzhou", "xihu", "西湖店"),
        ("hangzhou", "binjiang", "滨江店"),
        ("hangzhou", "yuhang", "余杭店"),
        ("nanjing", "xinjiekou", "新街口店"),
        ("nanjing", "hexi", "河西店"),
        ("nanjing", "xianlin", "仙林店"),
        ("suzhou", "guanqian", "观前店"),
        ("suzhou", "jinjihu", "金鸡湖店"),
        ("suzhou", "shishan", "狮山店"),
    ]
    stores = []
    for index, (city_code, store_slug, store_label) in enumerate(store_plan):
        city = next(row for row in cities if row["city_code"] == city_code)
        code = f"{city_code}-{store_slug}"
        stores.append({
            "store_id": uid(f"store:{code}"),
            "brand_id": brands[0]["brand_id"],
            "city_id": city["city_id"],
            "store_code": code,
            "store_name": f"梧桐咖啡·{city['city_name']}{store_label}",
            "opened_on": date(2024, 3, 1 + index),
            "status": "open",
            "created_at": CREATED,
        })

    employees = []
    staff_by_store: dict[uuid.UUID, dict[str, dict]] = {}
    for store in stores:
        manager = _employee(store, "store_manager", 1, "店长")
        baristas = [
            _employee(store, "barista", 1, "咖啡师甲"),
            _employee(store, "barista", 2, "咖啡师乙"),
        ]
        employees.extend([manager, *baristas])
        staff_by_store[store["store_id"]] = {
            "manager": manager,
            "baristas": baristas,
        }

    shifts = []
    day = WINDOW_START.date()
    day_index = 0
    while day < WINDOW_END.date():
        started = datetime(day.year, day.month, day.day, tzinfo=UTC)
        for store in stores:
            staff = staff_by_store[store["store_id"]]
            shifts.append(_shift(store, staff["manager"], day, started, started + timedelta(hours=8)))
            barista = staff["baristas"][day_index % 2]
            afternoon = started + timedelta(hours=4)
            shifts.append(_shift(store, barista, day, afternoon, afternoon + timedelta(hours=8)))
        day += timedelta(days=1)
        day_index += 1

    tiers = [
        ("guest", "见习", 1, "0.00"),
        ("silver", "银叶", 2, "60.00"),
        ("gold", "金叶", 3, "180.00"),
        ("black", "黑叶", 4, "450.00"),
    ]
    member_tiers = [
        {
            "tier_id": uid(f"tier:{code}"),
            "tier_code": code,
            "tier_name": name,
            "rank_no": rank,
            "min_paid_cny": Decimal(minimum),
            "created_at": CREATED,
        }
        for code, name, rank, minimum in tiers
    ]
    tier_by_code = {row["tier_code"]: row for row in member_tiers}

    ingredient_plan = [
        ("beans", "咖啡豆", "g", "0.1200"),
        ("milk", "牛奶", "ml", "0.0080"),
        ("water", "水", "ml", "0.0002"),
        ("syrup", "糖浆", "ml", "0.0500"),
        ("tea", "茶叶", "g", "0.0900"),
        ("cream", "奶油", "g", "0.0600"),
        ("cocoa", "可可", "g", "0.0700"),
        ("cup", "杯子", "piece", "0.3500"),
    ]
    ingredients = [
        {
            "ingredient_id": uid(f"ingredient:{code}"),
            "ingredient_code": code,
            "ingredient_name": name,
            "unit_name": unit,
            "unit_cost_cny": Decimal(cost),
            "created_at": CREATED,
        }
        for code, name, unit, cost in ingredient_plan
    ]
    ingredient_by_code = {row["ingredient_code"]: row for row in ingredients}

    drink_plan = [
        ("americano", "美式", "22.00", ("beans", "18"), ("water", "180"), ("cup", "1")),
        ("latte", "拿铁", "28.00", ("beans", "18"), ("milk", "220"), ("cup", "1")),
        ("cappuccino", "卡布奇诺", "28.00", ("beans", "18"), ("milk", "160"), ("cup", "1")),
        ("mocha", "摩卡", "32.00", ("beans", "18"), ("milk", "180"), ("cocoa", "15"), ("cup", "1")),
        ("oat_latte", "燕麦拿铁", "32.00", ("beans", "18"), ("milk", "200"), ("cup", "1")),
        ("vanilla_latte", "香草拿铁", "32.00", ("beans", "18"), ("milk", "200"), ("syrup", "20"), ("cup", "1")),
        ("cold_brew", "冷萃", "30.00", ("beans", "22"), ("water", "200"), ("cup", "1")),
        ("black_tea", "红茶", "22.00", ("tea", "6"), ("water", "250"), ("cup", "1")),
        ("jasmine_tea", "茉莉花茶", "24.00", ("tea", "6"), ("water", "250"), ("cup", "1")),
        ("cocoa", "热可可", "26.00", ("cocoa", "20"), ("milk", "220"), ("cup", "1")),
        ("cream_americano", "奶油美式", "30.00", ("beans", "18"), ("water", "160"), ("cream", "20"), ("cup", "1")),
        ("syrup_americano", "香草美式", "26.00", ("beans", "18"), ("water", "180"), ("syrup", "15"), ("cup", "1")),
    ]
    drinks = []
    recipes = []
    for code, name, price, *parts in drink_plan:
        drink_id = uid(f"drink:{code}")
        drinks.append({
            "drink_id": drink_id,
            "drink_code": code,
            "drink_name": name,
            "base_price_cny": Decimal(price),
            "status": "on_sale",
            "created_at": CREATED,
        })
        for ingredient_code, quantity in parts:
            recipes.append({
                "recipe_id": uid(f"recipe:{code}:{ingredient_code}"),
                "drink_id": drink_id,
                "ingredient_id": ingredient_by_code[ingredient_code]["ingredient_id"],
                "quantity": Decimal(quantity).quantize(QTY),
                "created_at": CREATED,
            })
    specs = []
    spec_choices = [("S", "小杯", "0.00"), ("M", "中杯", "3.00"), ("L", "大杯", "6.00")]
    specs_by_drink: dict[uuid.UUID, list[dict]] = defaultdict(list)
    for drink in drinks:
        for spec_code, spec_name, delta in spec_choices:
            row = {
                "spec_id": uid(f"spec:{drink['drink_code']}:{spec_code}"),
                "drink_id": drink["drink_id"],
                "spec_code": spec_code,
                "spec_name": spec_name,
                "price_delta_cny": Decimal(delta),
                "created_at": CREATED,
            }
            specs.append(row)
            specs_by_drink[drink["drink_id"]].append(row)
    cup_cost = _cup_costs(recipes, ingredients)

    platforms = [
        ("meituan", "美团", "0.1800"),
        ("eleme", "饿了么", "0.1500"),
        ("wutong_delivery", "梧桐外送", "0.0800"),
    ]
    delivery_platforms = [
        {
            "platform_id": uid(f"platform:{code}"),
            "platform_code": code,
            "platform_name": name,
            "commission_rate": Decimal(rate),
            "created_at": CREATED,
        }
        for code, name, rate in platforms
    ]
    rate_by_platform = {
        row["platform_id"]: row["commission_rate"] for row in delivery_platforms
    }
    platform_stores = []
    stores_by_platform: dict[uuid.UUID, list[dict]] = defaultdict(list)
    for store_index, store in enumerate(stores):
        attached = delivery_platforms[:2]
        if store_index % 2 == 0:
            attached = delivery_platforms
        for platform in attached:
            row = {
                "platform_store_id": uid(
                    f"platform-store:{platform['platform_code']}:{store['store_code']}"
                ),
                "platform_id": platform["platform_id"],
                "store_id": store["store_id"],
                "external_store_code": (
                    f"{platform['platform_code']}-{store['store_code']}"
                ),
                "status": "active",
                "created_at": CREATED,
            }
            platform_stores.append(row)
            stores_by_platform[store["store_id"]].append(row)

    members = []
    for index in range(1, MEMBER_COUNT + 1):
        store = stores[(index - 1) % len(stores)]
        members.append({
            "member_id": uid(f"member:{index}"),
            "tier_id": tier_by_code["guest"]["tier_id"],
            "home_store_id": store["store_id"],
            "mobile_phone": format_mobile(index),
            "nickname": NICKNAMES[(index - 1) % len(NICKNAMES)],
            "registered_at": WINDOW_START + timedelta(days=(index - 1) % 60, hours=9),
            "status": "active",
            "created_at": CREATED,
            "_index": index,
        })

    principal_left = {
        member["member_id"]: TOPUP_PRINCIPAL
        for member in members
        if member["_index"] <= STORED_VALUE_MEMBERS
    }
    orders = []
    order_items = []
    payments = []
    refunds = []
    ledgers = []
    point_ledgers = []
    coupons = []
    order_seq = 0
    coupon_seq = 0

    for member in members:
        order_count = 16 if member["_index"] % 10 == 0 else 2 + (member["_index"] % 4)
        for nth in range(order_count):
            order_seq += 1
            ordered_at = _order_time(rng, member["registered_at"], nth)
            channel = weighted(rng, [(55, "dine_in"), (20, "pickup"), (25, "delivery")])
            if rng.random() < 0.8:
                store = next(
                    row for row in stores if row["store_id"] == member["home_store_id"]
                )
            else:
                store = rng.choice(stores)
            platform_store = None
            if channel == "delivery":
                platform_store = rng.choice(stores_by_platform[store["store_id"]])

            item_count = 1 + rng.randrange(3)
            drafted = []
            list_amount = Decimal("0.00")
            for _ in range(item_count):
                drink = rng.choice(drinks)
                spec = rng.choice(specs_by_drink[drink["drink_id"]])
                quantity = 1 if rng.random() < 0.75 else 2
                unit = money(drink["base_price_cny"] + spec["price_delta_cny"])
                line_list = money(unit * quantity)
                line_cost = money(cup_cost[drink["drink_id"]] * quantity)
                drafted.append({
                    "order_item_id": uid(f"item:{order_seq}:{len(drafted)}"),
                    "drink_id": drink["drink_id"],
                    "spec_id": spec["spec_id"],
                    "quantity": quantity,
                    "list_unit_price": unit,
                    "list_amount": line_list,
                    "ingredient_cost_cny": line_cost,
                    "created_at": ordered_at,
                })
                list_amount += line_list

            discount = Decimal("0.00")
            if rng.random() < 0.22:
                discount = min(Decimal(rng.choice(("5.00", "8.00", "12.00"))), list_amount)
            roll = rng.random()
            cancelled = roll < 0.08
            paid_amount = order_paid_amount(
                list_amount=list_amount,
                discount_amount=discount,
                cancelled=cancelled,
            )
            if paid_amount == 0:
                status = "cancelled" if cancelled else "completed"
            elif cancelled:
                status = "cancelled"
            elif roll < 0.14:
                status = "refunded"
            elif roll < 0.18:
                status = "partial_refunded"
            elif roll < 0.32:
                status = "paid"
            else:
                status = "completed"

            order_id = uid(f"order:{order_seq}")
            order = {
                "order_id": order_id,
                "order_no": f"WT{ordered_at:%Y%m%d}{order_seq:06d}",
                "member_id": member["member_id"],
                "store_id": store["store_id"],
                "platform_store_id": (
                    None if platform_store is None else platform_store["platform_store_id"]
                ),
                "channel": channel,
                "status": status,
                "list_amount": list_amount,
                "discount_amount": discount,
                "paid_amount": paid_amount,
                "price_currency": "CNY",
                "ordered_at": ordered_at,
                "created_at": ordered_at,
            }
            orders.append(order)
            for item in drafted:
                item["order_id"] = order_id
                order_items.append(item)

            if discount > 0:
                coupon_seq += 1
                coupons.append({
                    "coupon_id": uid(f"coupon:used:{coupon_seq}"),
                    "member_id": member["member_id"],
                    "coupon_code": f"CP{coupon_seq:06d}",
                    "face_value_cny": discount,
                    "status": "used",
                    "used_order_id": order_id,
                    "issued_at": member["registered_at"],
                    "used_at": ordered_at,
                    "created_at": member["registered_at"],
                })

            if paid_amount <= 0:
                continue

            method = _payment_method(rng, member["member_id"], paid_amount, principal_left)
            payment_id = uid(f"payment:{order_seq}")
            payments.append({
                "payment_id": payment_id,
                "order_id": order_id,
                "method": method,
                "paid_amount": paid_amount,
                "paid_at": ordered_at,
                "created_at": ordered_at,
            })
            if method == "stored_value":
                _stored_value_movement(
                    ledgers,
                    member_id=member["member_id"],
                    order_id=order_id,
                    occurred_at=ordered_at,
                    amount=-paid_amount,
                    entry_type="spend",
                    key=f"spend:{order_seq}",
                )
                principal_left[member["member_id"]] -= paid_amount

            refund_amount = Decimal("0.00")
            if status == "refunded":
                refund_amount = paid_amount
            elif status == "partial_refunded":
                refund_amount = money(paid_amount / 2)
                if refund_amount <= 0:
                    refund_amount = MONEY
            if refund_amount > 0:
                refunds.append({
                    "refund_id": uid(f"refund:{order_seq}"),
                    "order_id": order_id,
                    "payment_id": payment_id,
                    "refund_amount": refund_amount,
                    "reason_code": rng.choice(
                        ("customer_request", "wrong_drink", "quality")
                    ),
                    "refunded_at": min(ordered_at + timedelta(days=2), WINDOW_END - timedelta(hours=1)),
                    "created_at": ordered_at,
                })
                if method == "stored_value":
                    _stored_value_movement(
                        ledgers,
                        member_id=member["member_id"],
                        order_id=order_id,
                        occurred_at=ordered_at + timedelta(days=2),
                        amount=refund_amount,
                        entry_type="refund",
                        key=f"refund:{order_seq}",
                    )
                    principal_left[member["member_id"]] += refund_amount

            earned = int(paid_amount)
            if earned:
                point_ledgers.append({
                    "point_ledger_id": uid(f"points:earn:{order_seq}"),
                    "member_id": member["member_id"],
                    "order_id": order_id,
                    "points_delta": earned,
                    "reason_code": "earn",
                    "occurred_at": ordered_at,
                    "created_at": ordered_at,
                })
            reversed_points = int(refund_amount)
            if reversed_points:
                point_ledgers.append({
                    "point_ledger_id": uid(f"points:refund:{order_seq}"),
                    "member_id": member["member_id"],
                    "order_id": order_id,
                    "points_delta": -reversed_points,
                    "reason_code": "refund",
                    "occurred_at": ordered_at,
                    "created_at": ordered_at,
                })

    for index in range(1, 101):
        coupon_seq += 1
        member = members[index - 1]
        expired = index % 2 == 0
        coupons.append({
            "coupon_id": uid(f"coupon:open:{index}"),
            "member_id": member["member_id"],
            "coupon_code": f"CP{coupon_seq:06d}",
            "face_value_cny": Decimal("8.00") if index % 2 else Decimal("12.00"),
            "status": "expired" if expired else "issued",
            "used_order_id": None,
            "issued_at": member["registered_at"],
            "used_at": None,
            "created_at": member["registered_at"],
        })

    recognized_paid: dict[uuid.UUID, Decimal] = defaultdict(lambda: Decimal("0.00"))
    for order in orders:
        if order["status"] in RECOGNIZED:
            recognized_paid[order["member_id"]] += order["paid_amount"]
    for member in members:
        member["tier_id"] = tier_by_code[_tier_code(recognized_paid[member["member_id"]])][
            "tier_id"
        ]
        del member["_index"]

    accounts = []
    for member_index in range(1, STORED_VALUE_MEMBERS + 1):
        member = members[member_index - 1]
        member_id = member["member_id"]
        account_id = uid(f"account:{member_index}")
        topup_at = member["registered_at"]
        _stored_value_movement(
            ledgers,
            member_id=member_id,
            order_id=None,
            occurred_at=topup_at,
            amount=TOPUP_PRINCIPAL,
            entry_type="topup",
            key=f"topup:{member_index}",
            account_id=account_id,
        )
        _stored_value_movement(
            ledgers,
            member_id=member_id,
            order_id=None,
            occurred_at=topup_at,
            amount=TOPUP_BONUS,
            entry_type="bonus",
            key=f"bonus:{member_index}",
            account_id=account_id,
        )
        accounts.append({
            "account_id": account_id,
            "member_id": member_id,
            "created_at": topup_at,
        })
    account_by_member = {row["member_id"]: row["account_id"] for row in accounts}
    for ledger in ledgers:
        if "account_id" not in ledger:
            ledger["account_id"] = account_by_member[ledger["member_id"]]
    balances: dict[uuid.UUID, list[Decimal]] = defaultdict(
        lambda: [Decimal("0.00"), Decimal("0.00"), Decimal("0.00")]
    )
    for ledger in ledgers:
        bucket = balances[ledger["account_id"]]
        bucket[0] += ledger["amount"]
        bucket[1] += ledger["principal_amount"]
        bucket[2] += ledger["bonus_amount"]
    for account in accounts:
        amount, principal, bonus = balances[account["account_id"]]
        account["balance"] = money(amount)
        account["principal_balance"] = money(principal)
        account["bonus_balance"] = money(bonus)

    settlements = _settlements(orders, platform_stores, rate_by_platform)
    inventories, purchase_orders, purchase_items, wastes = _supply(
        orders, order_items, stores, ingredients, recipes, months
    )
    dataset = {
        "org.brands": brands,
        "org.cities": cities,
        "org.stores": stores,
        "org.employees": employees,
        "org.shifts": shifts,
        "member.member_tiers": member_tiers,
        "member.members": members,
        "catalog.ingredients": ingredients,
        "catalog.drinks": drinks,
        "catalog.drink_specs": specs,
        "catalog.recipes": recipes,
        "channel.delivery_platforms": delivery_platforms,
        "channel.platform_stores": platform_stores,
        "trade.orders": orders,
        "trade.order_items": order_items,
        "trade.payments": payments,
        "trade.refunds": refunds,
        "member.stored_value_accounts": accounts,
        "member.stored_value_ledgers": ledgers,
        "member.point_ledgers": point_ledgers,
        "member.coupons": coupons,
        "supply.purchase_orders": purchase_orders,
        "supply.purchase_order_items": purchase_items,
        "supply.stock_wastes": wastes,
        "supply.store_inventories": inventories,
        "channel.platform_settlements": settlements,
    }
    _assert_consistent(dataset, specs)
    return dataset


def _employee(store: dict, role: str, nth: int, title: str) -> dict:
    return {
        "employee_id": uid(f"employee:{store['store_code']}:{role}:{nth}"),
        "store_id": store["store_id"],
        "employee_code": f"{store['store_code']}-{role[:1]}{nth}",
        "employee_name": f"{store['store_name']}{title}",
        "role_name": role,
        "status": "active",
        "hired_on": store["opened_on"],
        "created_at": CREATED,
    }


def _shift(store: dict, employee: dict, day: date, started: datetime, ended: datetime) -> dict:
    return {
        "shift_id": uid(f"shift:{store['store_code']}:{employee['employee_code']}:{day.isoformat()}"),
        "store_id": store["store_id"],
        "employee_id": employee["employee_id"],
        "shift_date": day,
        "started_at": started,
        "ended_at": ended,
        "created_at": started,
    }


def _order_time(rng: random.Random, registered_at: datetime, nth: int) -> datetime:
    ordered_at = registered_at + timedelta(days=1 + rng.randrange(280), hours=rng.randrange(8, 20))
    if ordered_at >= WINDOW_END:
        ordered_at = WINDOW_END - timedelta(hours=1 + (nth % 6))
    return ordered_at


def _payment_method(
    rng: random.Random,
    member_id: uuid.UUID,
    paid_amount: Decimal,
    principal_left: dict[uuid.UUID, Decimal],
) -> str:
    available = principal_left.get(member_id)
    if available is not None and available >= paid_amount and rng.random() < 0.35:
        return "stored_value"
    return weighted(rng, [(62, "wechat"), (23, "alipay"), (15, "cash")])


def _stored_value_movement(
    ledgers: list[dict],
    *,
    member_id: uuid.UUID,
    order_id: uuid.UUID | None,
    occurred_at: datetime,
    amount: Decimal,
    entry_type: str,
    key: str,
    account_id: uuid.UUID | None = None,
) -> None:
    amount = money(amount)
    if entry_type == "bonus":
        principal = Decimal("0.00")
        bonus = amount
    else:
        principal = amount
        bonus = Decimal("0.00")
    row = {
        "ledger_id": uid(f"sv:{key}"),
        "member_id": member_id,
        "order_id": order_id,
        "entry_type": entry_type,
        "amount": amount,
        "principal_amount": principal,
        "bonus_amount": bonus,
        "occurred_at": occurred_at,
        "created_at": occurred_at,
    }
    if account_id is not None:
        row["account_id"] = account_id
    ledgers.append(row)


def _tier_code(total: Decimal) -> str:
    if total >= Decimal("450.00"):
        return "black"
    if total >= Decimal("180.00"):
        return "gold"
    if total >= Decimal("60.00"):
        return "silver"
    return "guest"


def _cup_costs(recipes: list[dict], ingredients: list[dict]) -> dict[uuid.UUID, Decimal]:
    cost_by_ingredient = {
        row["ingredient_id"]: row["unit_cost_cny"] for row in ingredients
    }
    totals: dict[uuid.UUID, Decimal] = defaultdict(lambda: Decimal("0"))
    for recipe in recipes:
        totals[recipe["drink_id"]] += recipe["quantity"] * cost_by_ingredient[recipe["ingredient_id"]]
    return totals


def _settlements(
    orders: list[dict],
    platform_stores: list[dict],
    rate_by_platform: dict[uuid.UUID, Decimal],
) -> list[dict]:
    platform_of = {
        row["platform_store_id"]: row["platform_id"] for row in platform_stores
    }
    grosses: dict[tuple[uuid.UUID, date], Decimal] = defaultdict(lambda: Decimal("0.00"))
    for order in orders:
        if order["channel"] != "delivery" or order["status"] not in RECOGNIZED:
            continue
        period = order["ordered_at"].date().replace(day=1)
        grosses[(order["platform_store_id"], period)] += order["paid_amount"]
    rows = []
    for (platform_store_id, period), gross in sorted(grosses.items(), key=lambda item: (str(item[0][0]), item[0][1])):
        gross, commission, net = settlement_amounts(
            gross, rate_by_platform[platform_of[platform_store_id]]
        )
        rows.append({
            "settlement_id": uid(f"settlement:{platform_store_id}:{period.isoformat()}"),
            "platform_store_id": platform_store_id,
            "period_month": period,
            "gross_amount": gross,
            "commission_amount": commission,
            "net_amount": net,
            "created_at": datetime(period.year, period.month, 1, tzinfo=UTC),
        })
    return rows


def _supply(
    orders: list[dict],
    order_items: list[dict],
    stores: list[dict],
    ingredients: list[dict],
    recipes: list[dict],
    months: list[date],
) -> tuple[list[dict], list[dict], list[dict], list[dict]]:
    order_by_id = {row["order_id"]: row for row in orders}
    recipe_qty: dict[tuple[uuid.UUID, uuid.UUID], Decimal] = {
        (row["drink_id"], row["ingredient_id"]): row["quantity"] for row in recipes
    }
    consumed: dict[tuple[uuid.UUID, uuid.UUID, date], Decimal] = defaultdict(
        lambda: Decimal("0.000")
    )
    for item in order_items:
        order = order_by_id[item["order_id"]]
        if order["status"] == "cancelled":
            continue
        period = order["ordered_at"].date().replace(day=1)
        for (drink_id, ingredient_id), quantity in recipe_qty.items():
            if drink_id != item["drink_id"]:
                continue
            consumed[(order["store_id"], ingredient_id, period)] += (
                quantity * item["quantity"]
            ).quantize(QTY)

    bean_id = next(
        row["ingredient_id"] for row in ingredients if row["ingredient_code"] == "beans"
    )
    purchase_orders = []
    purchase_items = []
    wastes = []
    on_hand: dict[tuple[uuid.UUID, uuid.UUID], Decimal] = defaultdict(
        lambda: Decimal("0.000")
    )
    for store in stores:
        for period in months:
            po_id = uid(f"po:{store['store_code']}:{period.isoformat()}")
            ordered_at = datetime(period.year, period.month, 1, 2, tzinfo=UTC)
            po_items = []
            for ingredient in ingredients:
                key = (store["store_id"], ingredient["ingredient_id"], period)
                waste_qty = Decimal("0.200") if ingredient["ingredient_id"] == bean_id else Decimal("0.000")
                quantity = (consumed[key] + waste_qty + Decimal("1.000")).quantize(QTY)
                line_cost = money(quantity * ingredient["unit_cost_cny"])
                po_items.append({
                    "po_item_id": uid(
                        f"po-item:{store['store_code']}:{ingredient['ingredient_code']}:{period.isoformat()}"
                    ),
                    "purchase_order_id": po_id,
                    "ingredient_id": ingredient["ingredient_id"],
                    "quantity": quantity,
                    "unit_cost_cny": ingredient["unit_cost_cny"],
                    "line_cost_cny": line_cost,
                    "created_at": ordered_at,
                })
                on_hand[(store["store_id"], ingredient["ingredient_id"])] += quantity
                on_hand[(store["store_id"], ingredient["ingredient_id"])] -= consumed[key]
                on_hand[(store["store_id"], ingredient["ingredient_id"])] -= waste_qty
                if waste_qty > 0:
                    wastes.append({
                        "waste_id": uid(
                            f"waste:{store['store_code']}:{period.isoformat()}"
                        ),
                        "store_id": store["store_id"],
                        "ingredient_id": ingredient["ingredient_id"],
                        "quantity": waste_qty,
                        "waste_reason": "expired" if period.month % 2 else "spilled",
                        "wasted_at": ordered_at,
                        "created_at": ordered_at,
                    })
            purchase_orders.append({
                "purchase_order_id": po_id,
                "store_id": store["store_id"],
                "po_no": f"PO-{store['store_code']}-{period:%Y%m}",
                "ordered_at": ordered_at,
                "status": "received",
                "total_cost_cny": money(sum(item["line_cost_cny"] for item in po_items)),
                "created_at": ordered_at,
            })
            purchase_items.extend(po_items)

    inventories = [
        {
            "inventory_id": uid(f"inventory:{store_id}:{ingredient_id}"),
            "store_id": store_id,
            "ingredient_id": ingredient_id,
            "quantity_on_hand": quantity.quantize(QTY),
            "created_at": CREATED,
        }
        for (store_id, ingredient_id), quantity in sorted(on_hand.items(), key=lambda item: (str(item[0][0]), str(item[0][1])))
    ]
    return inventories, purchase_orders, purchase_items, wastes


def _assert_consistent(dataset: dict[str, list[dict]], specs: list[dict]) -> None:
    phones = [row["mobile_phone"] for row in dataset["member.members"]]
    if len(phones) != len(set(phones)):
        raise RuntimeError("duplicate mobile phones")
    if phones[0] != "+8613900000001" or phones[RESERVED_PHONE_COUNT - 1] != "+8613900000080":
        raise RuntimeError("reserved phone band drifted")
    spec_drink = {row["spec_id"]: row["drink_id"] for row in specs}
    items_by_order: dict[uuid.UUID, Decimal] = defaultdict(lambda: Decimal("0.00"))
    for item in dataset["trade.order_items"]:
        if spec_drink[item["spec_id"]] != item["drink_id"]:
            raise RuntimeError("spec does not belong to the drink")
        items_by_order[item["order_id"]] += item["list_amount"]
    for order in dataset["trade.orders"]:
        if items_by_order[order["order_id"]] != order["list_amount"]:
            raise RuntimeError(f"order {order['order_no']} list amount drifted")
    payments = {row["order_id"]: row for row in dataset["trade.payments"]}
    for order in dataset["trade.orders"]:
        payment = payments.get(order["order_id"])
        if order["paid_amount"] > 0 and payment is None:
            raise RuntimeError("paid order missing payment")
        if order["paid_amount"] == 0 and payment is not None:
            raise RuntimeError("zero order has a payment")
        if payment is not None and payment["paid_amount"] != order["paid_amount"]:
            raise RuntimeError("payment amount drifted")
    for account in dataset["member.stored_value_accounts"]:
        if account["balance"] < 0 or account["principal_balance"] < 0:
            raise RuntimeError("stored value went negative")
    if len(dataset) != 26:
        raise RuntimeError(f"expected 26 tables, got {len(dataset)}")


def summarize(dataset: dict[str, list[dict]]) -> dict[str, str]:
    orders = dataset["trade.orders"]
    payments = dataset["trade.payments"]
    payment_by_order = {row["order_id"]: row for row in payments}
    settlements = dataset["channel.platform_settlements"]

    def cash(channel: str | None = None) -> Decimal:
        total = Decimal("0.00")
        for order in orders:
            if order["status"] not in RECOGNIZED:
                continue
            if channel is not None and order["channel"] != channel:
                continue
            payment = payment_by_order.get(order["order_id"])
            if payment and payment["method"] in {"wechat", "alipay", "cash"}:
                total += payment["paid_amount"]
        return total

    delivery_paid = sum(
        (
            order["paid_amount"]
            for order in orders
            if order["channel"] == "delivery" and order["status"] in RECOGNIZED
        ),
        Decimal("0.00"),
    )
    stored = sum(
        (
            row["paid_amount"]
            for row in payments
            if row["method"] == "stored_value"
            and next(order for order in orders if order["order_id"] == row["order_id"])["status"]
            in RECOGNIZED
        ),
        Decimal("0.00"),
    )
    tiers = {row["tier_id"]: row["tier_code"] for row in dataset["member.member_tiers"]}
    tier_counts: dict[str, int] = defaultdict(int)
    for member in dataset["member.members"]:
        tier_counts[tiers[member["tier_id"]]] += 1
    return {
        "members": str(len(dataset["member.members"])),
        "orders": str(len(orders)),
        "stores": str(len(dataset["org.stores"])),
        "dine_in_cash": str(cash("dine_in")),
        "cash_receipts": str(cash()),
        "stored_value_payments": str(stored),
        "delivery_paid": str(delivery_paid),
        "settlement_gross": str(sum((row["gross_amount"] for row in settlements), Decimal("0.00"))),
        "settlement_net": str(sum((row["net_amount"] for row in settlements), Decimal("0.00"))),
        "tiers": str(dict(tier_counts)),
    }


if __name__ == "__main__":
    data = build_dataset()
    for key, value in summarize(data).items():
        print(f"{key}={value}")
