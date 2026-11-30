-- 梧桐咖啡经营库：外键、索引、COMMENT

ALTER TABLE org.stores
    ADD CONSTRAINT fk_stores_brand
    FOREIGN KEY (brand_id) REFERENCES org.brands (brand_id),
    ADD CONSTRAINT fk_stores_city
    FOREIGN KEY (city_id) REFERENCES org.cities (city_id);

ALTER TABLE org.employees
    ADD CONSTRAINT fk_employees_store
    FOREIGN KEY (store_id) REFERENCES org.stores (store_id);

ALTER TABLE org.shifts
    ADD CONSTRAINT fk_shifts_store
    FOREIGN KEY (store_id) REFERENCES org.stores (store_id),
    ADD CONSTRAINT fk_shifts_employee
    FOREIGN KEY (employee_id) REFERENCES org.employees (employee_id);

ALTER TABLE member.members
    ADD CONSTRAINT fk_members_tier
    FOREIGN KEY (tier_id) REFERENCES member.member_tiers (tier_id),
    ADD CONSTRAINT fk_members_home_store
    FOREIGN KEY (home_store_id) REFERENCES org.stores (store_id);

ALTER TABLE member.stored_value_accounts
    ADD CONSTRAINT fk_stored_value_accounts_member
    FOREIGN KEY (member_id) REFERENCES member.members (member_id);

ALTER TABLE member.stored_value_ledgers
    ADD CONSTRAINT fk_stored_value_ledgers_account
    FOREIGN KEY (account_id) REFERENCES member.stored_value_accounts (account_id),
    ADD CONSTRAINT fk_stored_value_ledgers_member
    FOREIGN KEY (member_id) REFERENCES member.members (member_id),
    ADD CONSTRAINT fk_stored_value_ledgers_order
    FOREIGN KEY (order_id) REFERENCES trade.orders (order_id);

ALTER TABLE member.point_ledgers
    ADD CONSTRAINT fk_point_ledgers_member
    FOREIGN KEY (member_id) REFERENCES member.members (member_id),
    ADD CONSTRAINT fk_point_ledgers_order
    FOREIGN KEY (order_id) REFERENCES trade.orders (order_id);

ALTER TABLE member.coupons
    ADD CONSTRAINT fk_coupons_member
    FOREIGN KEY (member_id) REFERENCES member.members (member_id),
    ADD CONSTRAINT fk_coupons_order
    FOREIGN KEY (used_order_id) REFERENCES trade.orders (order_id);

ALTER TABLE catalog.drink_specs
    ADD CONSTRAINT fk_drink_specs_drink
    FOREIGN KEY (drink_id) REFERENCES catalog.drinks (drink_id);

ALTER TABLE catalog.recipes
    ADD CONSTRAINT fk_recipes_drink
    FOREIGN KEY (drink_id) REFERENCES catalog.drinks (drink_id),
    ADD CONSTRAINT fk_recipes_ingredient
    FOREIGN KEY (ingredient_id) REFERENCES catalog.ingredients (ingredient_id);

ALTER TABLE channel.platform_stores
    ADD CONSTRAINT fk_platform_stores_platform
    FOREIGN KEY (platform_id) REFERENCES channel.delivery_platforms (platform_id),
    ADD CONSTRAINT fk_platform_stores_store
    FOREIGN KEY (store_id) REFERENCES org.stores (store_id);

ALTER TABLE trade.orders
    ADD CONSTRAINT fk_orders_member
    FOREIGN KEY (member_id) REFERENCES member.members (member_id),
    ADD CONSTRAINT fk_orders_store
    FOREIGN KEY (store_id) REFERENCES org.stores (store_id),
    ADD CONSTRAINT fk_orders_platform_store
    FOREIGN KEY (platform_store_id) REFERENCES channel.platform_stores (platform_store_id);

ALTER TABLE trade.order_items
    ADD CONSTRAINT fk_order_items_order
    FOREIGN KEY (order_id) REFERENCES trade.orders (order_id),
    ADD CONSTRAINT fk_order_items_drink
    FOREIGN KEY (drink_id) REFERENCES catalog.drinks (drink_id),
    ADD CONSTRAINT fk_order_items_spec
    FOREIGN KEY (spec_id) REFERENCES catalog.drink_specs (spec_id);

ALTER TABLE trade.payments
    ADD CONSTRAINT fk_payments_order
    FOREIGN KEY (order_id) REFERENCES trade.orders (order_id);

ALTER TABLE trade.refunds
    ADD CONSTRAINT fk_refunds_order
    FOREIGN KEY (order_id) REFERENCES trade.orders (order_id),
    ADD CONSTRAINT fk_refunds_payment
    FOREIGN KEY (payment_id) REFERENCES trade.payments (payment_id);

ALTER TABLE supply.store_inventories
    ADD CONSTRAINT fk_store_inventories_store
    FOREIGN KEY (store_id) REFERENCES org.stores (store_id),
    ADD CONSTRAINT fk_store_inventories_ingredient
    FOREIGN KEY (ingredient_id) REFERENCES catalog.ingredients (ingredient_id);

ALTER TABLE supply.purchase_orders
    ADD CONSTRAINT fk_purchase_orders_store
    FOREIGN KEY (store_id) REFERENCES org.stores (store_id);

ALTER TABLE supply.purchase_order_items
    ADD CONSTRAINT fk_po_items_order
    FOREIGN KEY (purchase_order_id) REFERENCES supply.purchase_orders (purchase_order_id),
    ADD CONSTRAINT fk_po_items_ingredient
    FOREIGN KEY (ingredient_id) REFERENCES catalog.ingredients (ingredient_id);

ALTER TABLE supply.stock_wastes
    ADD CONSTRAINT fk_stock_wastes_store
    FOREIGN KEY (store_id) REFERENCES org.stores (store_id),
    ADD CONSTRAINT fk_stock_wastes_ingredient
    FOREIGN KEY (ingredient_id) REFERENCES catalog.ingredients (ingredient_id);

ALTER TABLE channel.platform_settlements
    ADD CONSTRAINT fk_platform_settlements_store
    FOREIGN KEY (platform_store_id) REFERENCES channel.platform_stores (platform_store_id);

CREATE INDEX ix_stores_city ON org.stores (city_id);
CREATE INDEX ix_employees_store ON org.employees (store_id);
CREATE INDEX ix_shifts_store_date ON org.shifts (store_id, shift_date);
CREATE INDEX ix_members_home_store ON member.members (home_store_id);
CREATE INDEX ix_stored_value_ledgers_member ON member.stored_value_ledgers (member_id);
CREATE INDEX ix_stored_value_ledgers_order ON member.stored_value_ledgers (order_id);
CREATE INDEX ix_point_ledgers_member ON member.point_ledgers (member_id);
CREATE INDEX ix_coupons_member ON member.coupons (member_id);
CREATE INDEX ix_orders_member ON trade.orders (member_id);
CREATE INDEX ix_orders_store ON trade.orders (store_id);
CREATE INDEX ix_orders_ordered_at ON trade.orders (ordered_at);
CREATE INDEX ix_order_items_order ON trade.order_items (order_id);
CREATE INDEX ix_refunds_order ON trade.refunds (order_id);
CREATE INDEX ix_purchase_orders_store ON supply.purchase_orders (store_id);
CREATE INDEX ix_platform_stores_store ON channel.platform_stores (store_id);

COMMENT ON TABLE org.brands IS '品牌。当前只有梧桐咖啡';
COMMENT ON TABLE org.cities IS '门店所在城市';
COMMENT ON TABLE org.stores IS '经营门店，交易、库存和班次都挂在门店上';
COMMENT ON TABLE org.employees IS '门店员工。店长和咖啡师不是会员';
COMMENT ON TABLE org.shifts IS '员工班次，起止时间为 UTC';
COMMENT ON TABLE member.member_tiers IS '会员等级。按认可实付累计划分，不是储值余额';
COMMENT ON TABLE member.members IS '会员。mobile_phone 是未来与星海玩家对齐的稳定手机号';
COMMENT ON TABLE member.stored_value_accounts IS '储值账户。余额是对会员的负债，不是现金收入';
COMMENT ON TABLE member.stored_value_ledgers IS '储值流水。充值入账为正，点单扣款为负';
COMMENT ON TABLE member.point_ledgers IS '积分流水。earn 为获得，refund 为退款冲回';
COMMENT ON TABLE member.coupons IS '会员优惠券。已使用券的面额等于对应订单的优惠额';
COMMENT ON TABLE catalog.ingredients IS '原料及单位成本';
COMMENT ON TABLE catalog.drinks IS '在售饮品。base_price_cny 是中杯基准价，不是订单实收';
COMMENT ON TABLE catalog.drink_specs IS '饮品规格。price_delta_cny 加到饮品基准价上';
COMMENT ON TABLE catalog.recipes IS '标准配方。用量乘单位成本得到单杯原料成本';
COMMENT ON TABLE channel.delivery_platforms IS '外卖平台。commission_rate 是平台抽佣比例';
COMMENT ON TABLE channel.platform_stores IS '门店在某个外卖平台上的店铺';
COMMENT ON TABLE trade.orders IS '会员订单。paid_amount 是结账实付，list_amount 是标价合计';
COMMENT ON TABLE trade.order_items IS '订单明细。一行是一种饮品规格';
COMMENT ON TABLE trade.payments IS '订单支付。一单一笔。stored_value 是扣储值，不是现金收入';
COMMENT ON TABLE trade.refunds IS '退款。冲减原支付，不改写订单结账实付';
COMMENT ON TABLE supply.store_inventories IS '门店原料现存量';
COMMENT ON TABLE supply.purchase_orders IS '门店进货单。total_cost_cny 是采购成本，不是饮品收入';
COMMENT ON TABLE supply.purchase_order_items IS '进货明细';
COMMENT ON TABLE supply.stock_wastes IS '原料损耗';
COMMENT ON TABLE channel.platform_settlements IS '外卖月结。net_amount 是扣佣后结算给门店的金额';

COMMENT ON COLUMN member.members.mobile_phone IS 'E.164 手机号。+8613900000001 到 +8613900000080 预留给未来与星海玩家对齐，星海玩家表目前还没有这一列';
COMMENT ON COLUMN member.members.member_id IS '会员主键。订单、储值、积分、优惠券都引用它';
COMMENT ON COLUMN org.stores.store_id IS '门店主键。订单、库存、班次、外卖店铺都引用它';
COMMENT ON COLUMN trade.orders.list_amount IS '明细标价合计，含规格加价，未扣优惠';
COMMENT ON COLUMN trade.orders.discount_amount IS '优惠金额，通常来自已使用的优惠券面额';
COMMENT ON COLUMN trade.orders.paid_amount IS '顾客结账实付。取消单为 0。不等于外卖结算净额，也不等于现金收入';
COMMENT ON COLUMN trade.orders.price_currency IS '计价币种。梧桐订单只有 CNY，没有虚拟币';
COMMENT ON COLUMN trade.orders.channel IS '履约方式：dine_in 堂食，pickup 自取，delivery 外卖';
COMMENT ON COLUMN trade.order_items.ingredient_cost_cny IS '该明细的原料成本快照。不是实收，也不能直接当成利润';
COMMENT ON COLUMN trade.payments.method IS '支付方式：wechat、alipay、cash 是现金或第三方实收，stored_value 是储值扣款';
COMMENT ON COLUMN trade.payments.paid_amount IS '这一笔支付的金额。储值支付不要并进现金收入';
COMMENT ON COLUMN member.stored_value_accounts.balance IS '储值余额，等于本金余额加赠金余额，是负债';
COMMENT ON COLUMN member.stored_value_ledgers.amount IS '带符号的储值变动。正数入账，负数扣款';
COMMENT ON COLUMN channel.platform_settlements.gross_amount IS '该平台门店该月外卖认可订单的顾客实付合计';
COMMENT ON COLUMN channel.platform_settlements.commission_amount IS '按平台抽佣比例从 gross_amount 中扣除的佣金';
COMMENT ON COLUMN channel.platform_settlements.net_amount IS '扣佣后结算给门店的金额，等于 gross_amount 减 commission_amount';
