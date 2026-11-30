-- 梧桐咖啡金标准。认可订单状态：paid、completed、partial_refunded。
-- 取消单和全额退款单不计入实收。退款不改写 paid_amount。

-- Q01 dine_in_cash
SELECT COALESCE(SUM(p.paid_amount), 0) AS dine_in_cash
FROM trade.payments AS p
JOIN trade.orders AS o ON o.order_id = p.order_id
WHERE o.channel = 'dine_in'
  AND o.status IN ('paid', 'completed', 'partial_refunded')
  AND p.method IN ('wechat', 'alipay', 'cash');

-- Q02 cash_receipts
SELECT COALESCE(SUM(p.paid_amount), 0) AS cash_receipts
FROM trade.payments AS p
JOIN trade.orders AS o ON o.order_id = p.order_id
WHERE o.status IN ('paid', 'completed', 'partial_refunded')
  AND p.method IN ('wechat', 'alipay', 'cash');

-- Q02b stored_value_payments
SELECT COALESCE(SUM(p.paid_amount), 0) AS stored_value_payments
FROM trade.payments AS p
JOIN trade.orders AS o ON o.order_id = p.order_id
WHERE o.status IN ('paid', 'completed', 'partial_refunded')
  AND p.method = 'stored_value';

-- Q03 delivery_paid
SELECT COALESCE(SUM(o.paid_amount), 0) AS delivery_paid
FROM trade.orders AS o
WHERE o.channel = 'delivery'
  AND o.status IN ('paid', 'completed', 'partial_refunded');

-- Q04 settlement_net
SELECT COALESCE(SUM(s.net_amount), 0) AS settlement_net
FROM channel.platform_settlements AS s;

-- Q05 store_cash
SELECT st.store_name, COALESCE(SUM(p.paid_amount), 0) AS cash_receipts
FROM org.stores AS st
LEFT JOIN trade.orders AS o
  ON o.store_id = st.store_id
 AND o.status IN ('paid', 'completed', 'partial_refunded')
LEFT JOIN trade.payments AS p
  ON p.order_id = o.order_id
 AND p.method IN ('wechat', 'alipay', 'cash')
GROUP BY st.store_name
ORDER BY cash_receipts DESC, st.store_name ASC;

-- Q06 tier_ticket
SELECT t.tier_code,
       ROUND(SUM(o.paid_amount) / COUNT(*), 2) AS avg_ticket
FROM member.member_tiers AS t
JOIN member.members AS m ON m.tier_id = t.tier_id
JOIN trade.orders AS o ON o.member_id = m.member_id
WHERE o.status IN ('paid', 'completed', 'partial_refunded')
GROUP BY t.tier_code, t.rank_no
ORDER BY t.rank_no;
