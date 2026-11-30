# 梧桐咖啡

区域连锁咖啡。品牌只有梧桐咖啡，门店在上海、杭州、南京、苏州，每城 3 家，共 12 家。会员到店堂食、到店自取，或经美团、饿了么、梧桐外送下单。

数据窗口：2025-11-22 至 2026-11-22（UTC），不含结束日当天。

## 主链路

```text
进货入库 → 会员到店或外卖下单 → 饮品明细
        → 微信 / 支付宝 / 现金 / 储值支付
        → 扣原料、记积分
        → 外卖单按月结算给门店（已扣佣）
```

会员、门店员工、外卖平台不是同一类人。支付方式和外卖平台也不是同一件事。

## 两个枢纽

| 枢纽 | 列 | 挂在它上面的 |
|---|---|---|
| 会员 | `member.members.member_id` | 订单、储值、积分、优惠券 |
| 门店 | `org.stores.store_id` | 订单、员工、班次、库存、进货、外卖店铺 |

## 手机号

`member.members.mobile_phone` 是 `+86` 加 11 位数字。前 80 名会员固定为 `+8613900000001` 至 `+8613900000080`。

这列是以后和星海玩家对齐的键。星海玩家表还没有同名列，跨业务分析库这次不建。

## 金额不要混在一起

| 说法 | 看哪里 | 不能把它当成 |
|---|---|---|
| 饮品标价 | `trade.order_items.list_amount` 或订单 `list_amount` | 实收 |
| 结账实付 | `trade.orders.paid_amount` | 现金收入、外卖结算 |
| 现金及第三方实收 | `trade.payments.paid_amount`，且方式是 wechat / alipay / cash | 储值支付 |
| 储值余额 | `member.stored_value_accounts.balance` | 现金收入。这是负债 |
| 外卖结算 | `channel.platform_settlements.net_amount` | 顾客实付。中间已经扣了佣 |
| 原料成本 | `trade.order_items.ingredient_cost_cny`，或配方用量 × 单位成本 | 未声明口径的利润 |

订单 `price_currency` 只有 `CNY`。

认可实收的订单状态是 `paid`、`completed`、`partial_refunded`。`cancelled` 实付为 0。`refunded` 整单退出实收，退款行在 `trade.refunds`，不改写原来的 `paid_amount`。
