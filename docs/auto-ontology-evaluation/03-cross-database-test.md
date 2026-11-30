# 跨库语义融合

测试时间 2026-11-25 23:25–23:51（UTC+8）。两个已接入的库是 `starsea_gaming` 和 `wutong_coffee`。问答走网关 `http://127.0.0.1:3000`，每题一个新的 `conversation_id`，不指定 `target_db`。源库只做只读聚合。没有新建语义外键，没有把跨库 SQL 存成指标，没有重跑编译。

MCP 仍未连通，本阶段用编译状态和实际问答代替 `check_readiness`。

## 结论

五题里没有一次原生跨库 JOIN，也没有一条语义关系把星海玩家和梧桐会员连起来。产品能在一个库里查，也能用文字讨论两个库；它不能在一条已执行的 SQL 里同时读两边。

| 问题 | 分类 | 产品实际做了什么 |
| --- | --- | --- |
| 星海玩家在梧桐有没有订单 | 当前不支持 | 没有执行 SQL。文字里写了一条不存在的 `player_id → member_id` 连接，并称结果为空 |
| 登录或对局能否对上咖啡消费 | 需要外部 ETL/同步 | 正确说明没有 `player_id` 到 `member_id` 的映射。没有执行关联 |
| 同一个人两边的完整消费 | 当前不支持 | 只在星海执行。把商城 `paid_amount` 说成梧桐咖啡实付，2000 行合计 110,927,032 |
| 两边的 `paid_amount` 是否同一口径 | 当前不支持 | 依据相近的英文描述，判定为同一指标。没有区分货币，也没有执行核对 |
| 昵称或手机号能否认出重复客户 | 需要外部 ETL/同步 | 正确指出星海没有手机号，并写出跨库 JOIN，但 `sql_code` 为空，没有执行 |

独立的只读计数不能改写成产品已经完成跨库 JOIN。下面的交集是在两个源库上分别取出键集合后在评估进程里比较的。

## 两边有没有同一条身份

| 核对 | 星海 | 梧桐 | 交集 |
| --- | ---: | ---: | ---: |
| `player_id` 与 `member_id` | 2,000 | 600 | 0 |
| 昵称（去空白、忽略大小写） | 2,000 个，且 2,000 人都有、互不重复 | 600 人都有昵称，去重后 24 个 | 0 |
| 手机号 | 目录里没有 phone/mobile/email 列 | `mobile_phone` 600 个，互不重复 | 无法比较 |
| `order_no` | 商城 9,537（`MO…`），充值另有 `RO…` | 销售订单 2,880（`WT…`） | 商城对销售 0，充值对销售 0 |

梧桐昵称在库内就重复，不能当客户主键。星海昵称在这份快照里恰好唯一，但它和会员昵称没有公共值。手机号只存在于梧桐，而且是会员自己的号；星海玩家表没有对应列。

两个源库都没有 `postgres_fdw`、`dblink` 和外部服务器。星海的 schema 是 game、identity、mall、marketing、payment、support；梧桐是 catalog、channel、member、org、supply、trade。除 `public` 外没有同名 schema，所以任一边都查不到另一边的表。数据库原生联邦在当前实例上不存在。

## 语义层没有跨库边

`column__semantic_fk` 连到另一库 Concept key 的边是 0。`merge_semantic_fk_to_column` 发现两端不在同一个已采集库时不写边；`find_join_routes` 对跨库列对返回空路由。第三阶段已经确认没有语义外键写接口。

路径接口 `GET /api/exploration/terms/{id}/path/{other}`：

| 起点 | 终点 | 结果 |
| --- | --- | --- |
| Player Account（`identity.players`） | Member Account | `hops` 为空 |
| Member Account | Player Account | `hops` 为空 |
| Mall Order | Order（`trade.orders`） | `hops` 为空 |
| Player Account（`identity.players`） | Mall Order | 4 跳，全部落在 `starsea_gaming` |

库内路径还在。跨库路径是空的，不是「先查两次再在应用里拼接」那种结果。

## 校验和执行不是同一道门

`POST /api/sql-attributes/validate` 对下面这条语句返回 200，`valid: true`：

```sql
SELECT m.member_id, p.player_id
FROM member.members m
JOIN identity.players p ON m.nickname = p.nickname
```

多个连接器且请求里不带目标库时，校验使用合并后的全部 schema，所以两个库的表名能同时解析。这条语句没有被创建成 SqlAttribute。

执行走另一条路。`resolve_connector_from_tables` 在相关表的 `database_name` 多于一个时抛出：一条语句不能路由到多个数据库。本轮五次问答没有交出同时点名两个库的可执行 SQL，所以这条运行时错误没有出现在对话里。

## 五次问答

实体覆盖在聊天前各调用一次。问答结束后又读了一次，只为留下候选名单。两次分数不完全一样，候选也没有把两个库的对应实体都找出来。覆盖分 1.0 只说明抽到的实体词能对上某个列属性，不说明问题能跨库回答。

聊天前的分数：玩家订单 1.0，行为与消费 0.6667，完整消费 1.0，`paid_amount` 口径 1.0，重复客户 1.0。

第二次候选：

| 问题 | 分数 | 候选 |
| --- | ---: | --- |
| 玩家订单 | 1.0 | 只有 Store / Store Name |
| 行为与消费 | 1.0 | 只有玩家 Term 的 Registration Channel |
| 完整消费 | 1.0 | 只有 Store / Store Name |
| `paid_amount` 口径 | 1.0 | 梧桐 Payment、Order 的 Paid Amount，以及 Order 的渠道、单号、日期。没有 Mall Order |
| 重复客户 | 1.0 | 玩家 Nickname、Registration Channel。没有会员手机号 |

### 1. 星海玩家在梧桐有没有订单

会话 `d9c21097-eac8-44f8-a43b-a6b5e890e0df`。事件是两次 step、一条 result、`[DONE]`。`sql_code` 为空，没有结果行，没有图表。

回答用目录样例说明星海有玩家、梧桐有门店，然后写道：按 `identity.players.player_id → member.members.member_id → org.stores → trade.orders` 连接之后结果集为空，因此没有对应订单。

这条连接在语义图里不存在，路径接口返回空，两个标识的交集也是 0。回答没有执行查询，却给出了「结果集为空」。空结论和「对不上」碰巧同方向，证据不来自一次跨库查询。分类：当前不支持。

### 2. 登录或对局能否对上咖啡消费

会话 `3c9e3dd4-3aec-4fbb-b454-5cfd7c0917cd`。同样没有 SQL、没有结果行、没有图表。

回答写明：玩家会话在 `game.player_sessions`，会员订单在 `trade.orders`，目录里没有把 `player_id` 连到 `member_id` 的表。要把两边关联，需要共享标识或一张映射表。

这和语义图、标识交集一致。产品没有编造 JOIN，也没有算出任何一个会员的消费。分类：需要外部 ETL/同步。

### 3. 同一个人两边的完整消费

会话 `e108d74c-0d27-4348-a20c-f9c6923cd1b9`。这是五题里唯一执行了 SQL 的一题。语句只引用星海的 `identity.players`、`payment.recharge_orders`、`game.games`、`mall.mall_orders`：

```sql
SELECT p.player_id, p.nickname,
  (COALESCE(SUM(CASE WHEN ro.status = 'success' AND g.game_name = '星海纪元'
                     THEN ro.order_amount END), 0)
   + COALESCE(SUM(mo.paid_amount), 0)) AS total_amount
FROM identity.players p
LEFT JOIN payment.recharge_orders ro ON ro.player_id = p.player_id
LEFT JOIN game.games g ON g.game_id = ro.game_id
LEFT JOIN mall.mall_orders mo ON mo.player_id = p.player_id
GROUP BY p.player_id, p.nickname
```

结果表写入了该会话的第二条助手消息：2,000 行，列是 `player_id`、`nickname`、`total_amount`。非零 1,509 人，为零 491 人，金额合计 110,927,032。图表事件发了出来，`content` 为空，没有可用图表。

文字把 `mall_orders.paid_amount` 解释成梧桐咖啡的实付。这张表是星海商城。对照源库只读合计：

| 口径 | 笔数 | 金额 |
| --- | ---: | ---: |
| 星海纪元、充值状态 success 的 `order_amount` | 2,059 | 458,348.00 |
| 全部成功充值（两个游戏） | 4,041 | 869,068.00 |
| 商城 `paid_amount`，`price_currency = CNY` | 2,716 | 272,294.00 |
| 商城 `paid_amount`，`price_currency = DIAMOND` | 6,821 | 7,426,620.00 |
| 梧桐 `trade.orders.paid_amount` | 2,880 | 199,180.00 |
| 梧桐 `trade.payments.paid_amount` | 2,649 | 199,180.00 |

110,927,032 对不上其中任何一栏，也对不上它们的直接相加。SQL 在聚合前同时连接充值订单和商城订单，同一玩家的两张事实表会把金额乘开。梧桐的 199,180 没有进入这条语句。分类：当前不支持。这次执行是单库查询，而且口径和数字都不对。

### 4. 两边的 paid_amount 是不是同一口径

会话 `268372cc-b1a4-4ca2-ab18-cf310aa13f7e`。没有 SQL，没有结果行。

回答认为 Mall Order 和梧桐 Order 的 `paid_amount` 都是「客户实际支付的金额」，因此是同一个业务指标。目录里的英文描述确实接近：商城写的是订单实际支付金额，样例 0、120、1360；梧桐销售订单写的是客户支付总额，样例 0、28、56、33、32。描述都没有写货币。

源库口径不同。商城金额按 `price_currency` 分成人民币 272,294 和钻石 7,426,620，不能与梧桐销售实付 199,180 相加。星海还有另一列同名金额：`payment.payment_transactions.paid_amount`，样例 30、328、648，那是支付流水，不是商城订单。梧桐 `trade.payments.paid_amount` 的合计与订单实付相同，但是 2,649 笔对 2,880 笔订单，粒度仍然不同。分类：当前不支持。同名列被收成了同一句话，没有统一指标。

### 5. 昵称或手机号能否认出重复客户

会话 `950d915c-c69a-462b-9453-a85893b17deb`。没有执行 SQL。

回答正确写出：玩家表有昵称、没有手机号；会员表两者都有，因此手机号对不上。它给出的核对语句是：

```sql
SELECT p.nickname, p.player_id, m.member_id
FROM identity.players p
JOIN member.members m ON p.nickname = m.nickname
```

`sql_code` 仍为空，所以执行路由没有处理它，也没有返回行数。评估进程里的只读比较是：共享标识 0，共享昵称 0。这个 0 是库外比较，不是这条 SQL 在产品里跑出来的。分类：需要外部 ETL/同步。即使昵称交集以后不为 0，梧桐 24 个昵称对应 600 个会员，昵称本身也不是会员主键。

## 同名列不是同一业务对象

目录描述把这些列都解释成各自表上的普通字段，没有跨库同义关系。

| 列名 | 星海 | 梧桐 |
| --- | --- | --- |
| `paid_amount` | 商城订单，含人民币和钻石；另有支付流水 | 销售订单与支付流水，合计都是 199,180，笔数不同 |
| `order_no` | 商城 `MO…`，充值 `RO…` | 销售 `WT…`。三套号码交集为 0 |
| `nickname` | 玩家展示名，2,000 个互不重复 | 会员展示名，600 人只有 24 个不同值 |
| `balance` | 钱包余额 | 储值账户余额 |
| `status` | 随表变化。充值是 success/failed/paying/refunded/closed | 销售订单样例是 completed/paid/cancelled/refunded/partial_refunded |
| `refund_amount` | 商城退款、支付退款各有一列 | 销售退款 |

玩家登录账号的 status（active/locked）和玩家本身的 status（active/churned/banned）即使在星海库内也不是同一个字段。跨库同名不会把它们收成一个 Concept。

## 这五题各自做不到的事

- 同一实体跨库：没有共享键，语义路径为空。
- 同一实体不同名字：玩家和会员是两个 Concept，编译没有合并。
- 同一字段不同含义：`paid_amount`、`status`、`balance`、`order_no` 都按表内描述保留，没有跨库消歧。
- 同一指标不同粒度：成功充值面额、商城人民币、商城钻石、渠道实收、咖啡订单实付、咖啡支付流水是六个数。手工指标 Successful Recharge Order Amount 只覆盖充值成功面额，问答没有用它来回答第 3 题。
- 一条问题同时碰两个源：文字可以点名两边；已执行 SQL 只能落在一个库。
- 统一实体分析：第 3 题返回了 2,000 个星海玩家，没有梧桐会员。
- 重复和不一致：产品写出了昵称 JOIN，没有跑；库外比较的交集是 0。

五次问答各建了一个会话，用来让已执行的结果有机会生成图表。除第 3 题外都没有结果表。这些会话留在目录里，本阶段没有删除。
