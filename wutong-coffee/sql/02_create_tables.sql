-- 梧桐咖啡经营库：表与列约束。外键、索引和 COMMENT 在 03。

CREATE TABLE org.brands (
    brand_id    UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    brand_code  TEXT NOT NULL UNIQUE,
    brand_name  TEXT NOT NULL,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE org.cities (
    city_id     UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    city_code   TEXT NOT NULL UNIQUE,
    city_name   TEXT NOT NULL,
    province    TEXT NOT NULL,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE org.stores (
    store_id    UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    brand_id    UUID NOT NULL,
    city_id     UUID NOT NULL,
    store_code  TEXT NOT NULL UNIQUE,
    store_name  TEXT NOT NULL,
    opened_on   DATE NOT NULL,
    status      TEXT NOT NULL DEFAULT 'open',
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT ck_stores_status CHECK (status IN ('open', 'closed'))
);

CREATE TABLE org.employees (
    employee_id    UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    store_id       UUID NOT NULL,
    employee_code  TEXT NOT NULL UNIQUE,
    employee_name  TEXT NOT NULL,
    role_name      TEXT NOT NULL,
    status         TEXT NOT NULL DEFAULT 'active',
    hired_on       DATE NOT NULL,
    created_at     TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT ck_employees_role CHECK (
        role_name IN ('store_manager', 'barista')
    ),
    CONSTRAINT ck_employees_status CHECK (status IN ('active', 'left'))
);

CREATE TABLE org.shifts (
    shift_id     UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    store_id     UUID NOT NULL,
    employee_id  UUID NOT NULL,
    shift_date   DATE NOT NULL,
    started_at   TIMESTAMPTZ NOT NULL,
    ended_at     TIMESTAMPTZ NOT NULL,
    created_at   TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT ck_shifts_time CHECK (ended_at > started_at)
);

CREATE TABLE member.member_tiers (
    tier_id        UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tier_code      TEXT NOT NULL UNIQUE,
    tier_name      TEXT NOT NULL,
    rank_no        INTEGER NOT NULL UNIQUE,
    min_paid_cny   NUMERIC(12, 2) NOT NULL,
    created_at     TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT ck_member_tiers_min CHECK (min_paid_cny >= 0)
);

CREATE TABLE member.members (
    member_id      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tier_id        UUID NOT NULL,
    home_store_id  UUID NOT NULL,
    mobile_phone   TEXT NOT NULL UNIQUE,
    nickname       TEXT NOT NULL,
    registered_at  TIMESTAMPTZ NOT NULL,
    status         TEXT NOT NULL DEFAULT 'active',
    created_at     TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT ck_members_status CHECK (status IN ('active', 'frozen', 'closed')),
    CONSTRAINT ck_members_mobile CHECK (mobile_phone ~ '^\+861[3-9][0-9]{9}$')
);

CREATE TABLE member.stored_value_accounts (
    account_id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    member_id           UUID NOT NULL UNIQUE,
    balance             NUMERIC(12, 2) NOT NULL,
    principal_balance   NUMERIC(12, 2) NOT NULL,
    bonus_balance       NUMERIC(12, 2) NOT NULL,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT ck_stored_value_parts CHECK (
        balance = principal_balance + bonus_balance
        AND balance >= 0
        AND principal_balance >= 0
        AND bonus_balance >= 0
    )
);

CREATE TABLE member.stored_value_ledgers (
    ledger_id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    account_id         UUID NOT NULL,
    member_id          UUID NOT NULL,
    order_id           UUID,
    entry_type         TEXT NOT NULL,
    amount             NUMERIC(12, 2) NOT NULL,
    principal_amount   NUMERIC(12, 2) NOT NULL,
    bonus_amount       NUMERIC(12, 2) NOT NULL,
    occurred_at        TIMESTAMPTZ NOT NULL,
    created_at         TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT ck_stored_value_ledger_type CHECK (
        entry_type IN ('topup', 'bonus', 'spend', 'refund')
    ),
    CONSTRAINT ck_stored_value_ledger_parts CHECK (
        amount = principal_amount + bonus_amount
    )
);

CREATE TABLE member.point_ledgers (
    point_ledger_id  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    member_id        UUID NOT NULL,
    order_id         UUID,
    points_delta     INTEGER NOT NULL,
    reason_code      TEXT NOT NULL,
    occurred_at      TIMESTAMPTZ NOT NULL,
    created_at       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT ck_point_ledgers_reason CHECK (
        reason_code IN ('earn', 'refund')
    )
);

CREATE TABLE member.coupons (
    coupon_id      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    member_id      UUID NOT NULL,
    coupon_code    TEXT NOT NULL UNIQUE,
    face_value_cny NUMERIC(12, 2) NOT NULL,
    status         TEXT NOT NULL,
    used_order_id  UUID,
    issued_at      TIMESTAMPTZ NOT NULL,
    used_at        TIMESTAMPTZ,
    created_at     TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT ck_coupons_face CHECK (face_value_cny > 0),
    CONSTRAINT ck_coupons_status CHECK (status IN ('issued', 'used', 'expired')),
    CONSTRAINT ck_coupons_used CHECK (
        (status = 'used' AND used_order_id IS NOT NULL AND used_at IS NOT NULL)
        OR (status <> 'used' AND used_order_id IS NULL AND used_at IS NULL)
    )
);

CREATE TABLE catalog.ingredients (
    ingredient_id    UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    ingredient_code  TEXT NOT NULL UNIQUE,
    ingredient_name  TEXT NOT NULL,
    unit_name        TEXT NOT NULL,
    unit_cost_cny    NUMERIC(12, 4) NOT NULL,
    created_at       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT ck_ingredients_cost CHECK (unit_cost_cny >= 0)
);

CREATE TABLE catalog.drinks (
    drink_id        UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    drink_code      TEXT NOT NULL UNIQUE,
    drink_name      TEXT NOT NULL,
    base_price_cny  NUMERIC(12, 2) NOT NULL,
    status          TEXT NOT NULL DEFAULT 'on_sale',
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT ck_drinks_price CHECK (base_price_cny > 0),
    CONSTRAINT ck_drinks_status CHECK (status IN ('on_sale', 'off_sale'))
);

CREATE TABLE catalog.drink_specs (
    spec_id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    drink_id         UUID NOT NULL,
    spec_code        TEXT NOT NULL,
    spec_name        TEXT NOT NULL,
    price_delta_cny  NUMERIC(12, 2) NOT NULL,
    created_at       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_drink_specs UNIQUE (drink_id, spec_code)
);

CREATE TABLE catalog.recipes (
    recipe_id      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    drink_id       UUID NOT NULL,
    ingredient_id  UUID NOT NULL,
    quantity       NUMERIC(12, 3) NOT NULL,
    created_at     TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_recipes UNIQUE (drink_id, ingredient_id),
    CONSTRAINT ck_recipes_qty CHECK (quantity > 0)
);

CREATE TABLE channel.delivery_platforms (
    platform_id       UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    platform_code     TEXT NOT NULL UNIQUE,
    platform_name     TEXT NOT NULL,
    commission_rate   NUMERIC(6, 4) NOT NULL,
    created_at        TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT ck_platforms_rate CHECK (
        commission_rate >= 0 AND commission_rate <= 1
    )
);

CREATE TABLE channel.platform_stores (
    platform_store_id    UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    platform_id          UUID NOT NULL,
    store_id             UUID NOT NULL,
    external_store_code  TEXT NOT NULL UNIQUE,
    status               TEXT NOT NULL DEFAULT 'active',
    created_at           TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_platform_stores UNIQUE (platform_id, store_id),
    CONSTRAINT ck_platform_stores_status CHECK (status IN ('active', 'paused'))
);

CREATE TABLE trade.orders (
    order_id           UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    order_no           TEXT NOT NULL UNIQUE,
    member_id          UUID NOT NULL,
    store_id           UUID NOT NULL,
    platform_store_id  UUID,
    channel            TEXT NOT NULL,
    status             TEXT NOT NULL,
    list_amount        NUMERIC(12, 2) NOT NULL,
    discount_amount    NUMERIC(12, 2) NOT NULL,
    paid_amount        NUMERIC(12, 2) NOT NULL,
    price_currency     CHAR(3) NOT NULL DEFAULT 'CNY',
    ordered_at         TIMESTAMPTZ NOT NULL,
    created_at         TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT ck_orders_channel CHECK (
        channel IN ('dine_in', 'pickup', 'delivery')
    ),
    CONSTRAINT ck_orders_status CHECK (
        status IN ('paid', 'completed', 'cancelled', 'refunded', 'partial_refunded')
    ),
    CONSTRAINT ck_orders_delivery CHECK (
        (channel = 'delivery' AND platform_store_id IS NOT NULL)
        OR (channel <> 'delivery' AND platform_store_id IS NULL)
    ),
    CONSTRAINT ck_orders_amounts CHECK (
        list_amount >= 0
        AND discount_amount >= 0
        AND discount_amount <= list_amount
        AND paid_amount >= 0
        AND price_currency = 'CNY'
    ),
    CONSTRAINT ck_orders_paid_identity CHECK (
        (status = 'cancelled' AND paid_amount = 0)
        OR (
            status <> 'cancelled'
            AND paid_amount = list_amount - discount_amount
        )
    )
);

CREATE TABLE trade.order_items (
    order_item_id        UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    order_id             UUID NOT NULL,
    drink_id             UUID NOT NULL,
    spec_id              UUID NOT NULL,
    quantity             INTEGER NOT NULL,
    list_unit_price      NUMERIC(12, 2) NOT NULL,
    list_amount          NUMERIC(12, 2) NOT NULL,
    ingredient_cost_cny  NUMERIC(12, 2) NOT NULL,
    created_at           TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT ck_order_items_qty CHECK (quantity > 0),
    CONSTRAINT ck_order_items_amount CHECK (
        list_unit_price >= 0
        AND list_amount = list_unit_price * quantity
        AND ingredient_cost_cny >= 0
    )
);

CREATE TABLE trade.payments (
    payment_id    UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    order_id      UUID NOT NULL UNIQUE,
    method        TEXT NOT NULL,
    paid_amount   NUMERIC(12, 2) NOT NULL,
    paid_at       TIMESTAMPTZ NOT NULL,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT ck_payments_method CHECK (
        method IN ('wechat', 'alipay', 'cash', 'stored_value')
    ),
    CONSTRAINT ck_payments_amount CHECK (paid_amount > 0)
);

CREATE TABLE trade.refunds (
    refund_id      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    order_id       UUID NOT NULL,
    payment_id     UUID NOT NULL,
    refund_amount  NUMERIC(12, 2) NOT NULL,
    reason_code    TEXT NOT NULL,
    refunded_at    TIMESTAMPTZ NOT NULL,
    created_at     TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT ck_refunds_amount CHECK (refund_amount > 0),
    CONSTRAINT ck_refunds_reason CHECK (
        reason_code IN ('customer_request', 'wrong_drink', 'quality')
    )
);

CREATE TABLE supply.store_inventories (
    inventory_id      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    store_id          UUID NOT NULL,
    ingredient_id     UUID NOT NULL,
    quantity_on_hand  NUMERIC(14, 3) NOT NULL,
    created_at        TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_store_inventories UNIQUE (store_id, ingredient_id),
    CONSTRAINT ck_store_inventories_qty CHECK (quantity_on_hand >= 0)
);

CREATE TABLE supply.purchase_orders (
    purchase_order_id  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    store_id           UUID NOT NULL,
    po_no              TEXT NOT NULL UNIQUE,
    ordered_at         TIMESTAMPTZ NOT NULL,
    status             TEXT NOT NULL DEFAULT 'received',
    total_cost_cny     NUMERIC(12, 2) NOT NULL,
    created_at         TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT ck_purchase_orders_status CHECK (status IN ('received')),
    CONSTRAINT ck_purchase_orders_total CHECK (total_cost_cny >= 0)
);

CREATE TABLE supply.purchase_order_items (
    po_item_id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    purchase_order_id   UUID NOT NULL,
    ingredient_id       UUID NOT NULL,
    quantity            NUMERIC(14, 3) NOT NULL,
    unit_cost_cny       NUMERIC(12, 4) NOT NULL,
    line_cost_cny       NUMERIC(12, 2) NOT NULL,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_po_items UNIQUE (purchase_order_id, ingredient_id),
    CONSTRAINT ck_po_items_qty CHECK (quantity > 0 AND unit_cost_cny >= 0 AND line_cost_cny >= 0)
);

CREATE TABLE supply.stock_wastes (
    waste_id      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    store_id      UUID NOT NULL,
    ingredient_id UUID NOT NULL,
    quantity      NUMERIC(14, 3) NOT NULL,
    waste_reason  TEXT NOT NULL,
    wasted_at     TIMESTAMPTZ NOT NULL,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT ck_stock_wastes_qty CHECK (quantity > 0),
    CONSTRAINT ck_stock_wastes_reason CHECK (
        waste_reason IN ('expired', 'spilled')
    )
);

CREATE TABLE channel.platform_settlements (
    settlement_id      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    platform_store_id  UUID NOT NULL,
    period_month       DATE NOT NULL,
    gross_amount       NUMERIC(12, 2) NOT NULL,
    commission_amount  NUMERIC(12, 2) NOT NULL,
    net_amount         NUMERIC(12, 2) NOT NULL,
    created_at         TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_platform_settlements UNIQUE (platform_store_id, period_month),
    CONSTRAINT ck_settlements_identity CHECK (
        gross_amount >= 0
        AND commission_amount >= 0
        AND net_amount = gross_amount - commission_amount
    )
);
