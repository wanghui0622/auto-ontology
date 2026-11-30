# 指标口径

时间窗口：2025-11-22 ≤ `ordered_at` < 2026-11-22（UTC）。种子已经落在这个窗口里，查询不必再写时间条件。

认可订单：`trade.orders.status IN ('paid', 'completed', 'partial_refunded')`。

| 指标 | 口径 |
|---|---|
| 堂食现金实收 | 认可的堂食订单上，支付方式为 wechat / alipay / cash 的 `payments.paid_amount` |
| 现金及第三方实收 | 同上，不限堂食 / 自取 / 外卖 |
| 储值支付 | 认可订单上 `payments.method = 'stored_value'` 的金额。不计入现金实收 |
| 外卖顾客实付 | 认可的外卖订单 `orders.paid_amount` |
| 外卖结算净额 | `platform_settlements.net_amount` 合计。毛额等于外卖顾客实付，净额再减佣金 |
| 门店现金实收 | 按 `orders.store_id` 汇总现金及第三方实收 |
| 等级客单 | 认可订单的 `paid_amount` 按会员当前等级求平均，保留两位小数 |

等级按会员认可实付累计：不足 60 为见习，不足 180 为银叶，不足 450 为金叶，达到 450 为黑叶。客单是订单均值，不是累计值，所以金叶客单可以高于黑叶。

储值账户余额 = 流水 `amount` 之和。本金、赠金分别等于对应列之和。余额不是收入。

库存：`quantity_on_hand` = 进货数量 − 非取消订单的配方用量 − 损耗。
