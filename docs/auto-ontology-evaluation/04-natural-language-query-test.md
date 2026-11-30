# 自然语言查询

测试时间 2026-11-25 23:58 至 2026-11-26 00:29（UTC+8）。问答前 `GET /api/semantic-compilation/status` 为 `calculated: true`、`running: false`，最近成功仍是 2026-11-25 15:53（UTC+8）。MCP 未连通，23 题都走网关 `POST /api/chat/completions`，每题带 `conversation_id`，不指定 `target_db`。D17a 与 D17b 共用一个会话。源库只读合计用来核对，没有把两次单库查询说成产品的跨库结果。

推理步骤在每题里都是同一条管道：`react_sql_agent` 检索目录、尝试提交 SQL，然后经常落到 “Answering an information question”。最终 `thoughts` 没有单独的 Term、Mapping、Relationship 选择记录。`custom_analyses_used` 23 题都是空数组。

## 总结果

23 题里 7 题返回了已执行 SQL，16 题 `sql_code` 为空。7 次执行都发出了 `charts` 事件，`content` 长度都是 0，没有可用图表。执行成功的 7 题全部落在星海。梧桐的会员、月份、城市、门店排行、环比、储值账户都没有执行出结果。

| 判定 | 题 |
| --- | --- |
| 执行结果与源库一致 | B7、B8、C9、D13、D14、E20 |
| 执行了，但没有使用已定义指标 | A3。返回 458,348，那是「星海纪元」成功充值；已定义指标是全部成功充值 869,068 |
| 文字数字与源库一致，没有 SQL | A1 玩家 2,000；B5 玩家 2,000、账号 2,500、人均 1.25；D15 用户 2,000；D17a 门店 12 |
| 正确拒绝 | E21。目录里没有房租 |
| 给出了 SQL 或口径，没有执行 | A2、A4、C11、C12、D16 |
| 直接写不出查询 | B6、C10、D17b、D18、E19 |
| 概念指错库 | E22。把星海玩家改写成梧桐会员昵称含「星海」 |

对照值来自源库只读聚合：玩家 2,000；登录账号 2,500，其中 locked 237；玩家类型 free 1,400、light_payer 400、mid_payer 160、whale 40；对局 10,000 场、参与记录 20,104，场均 2.0104；商城订单星海纪元 4,875、星海远征 4,662；成功充值全部 4,041 笔、869,068.00，其中星海纪元 458,348.00；商城人民币实付 2,716 笔、272,294.00，钻石实付 6,821 笔、7,426,620.00；钱包流水 20,001，其中 `campaign_reward_id` 非空 3,142。梧桐会员 600；门店 12；储值账户 180；销售订单 2,880 笔、实付 199,180.00，币种全部是 CNY；品牌名是「梧桐咖啡」。订单时间从 2025-11 到 2026-10。全部实付最高的门店是梧桐咖啡·苏州观前店 21,806；若只留 `status = completed`，第一名变成梧桐咖啡·上海徐汇店 16,792。

## 十二项检查

1. 概念识别：星海侧的玩家、账号状态、玩家类型、对局、商城订单、钱包流水能对上表。梧桐侧经常检索到 `trade.orders`、`org.stores` 后仍不执行。E22 把玩家认成会员。
2. retrieve：每题 thoughts 都有 “Looking up the catalog” 或 “Searching for:”。E22 的文字还写了 schema 来自 retrieve。
3. Term：能点名 `identity.players`、`identity.player_accounts`、`mall.mall_orders`、`member.members`、`org.stores`。储值账户这题没有点到 Term。
4. Mapping：执行成功的 SQL 用了真实列名，例如 `player_type`、`account_status`、`campaign_reward_id`。
5. Relationship：B7、B8 的 JOIN 与物理外键一致。E20 直接过滤 `campaign_reward_id`，没有走缺失的那条语义边。
6. SQL Attribute：A3 的回答提到 Successful Recharge Order Amount，SQL 不是该指标的表达式，`custom_analyses_used` 为空。
7. SQL 生成：7 题生成并执行。A4、C11 把语句写在回答正文里，`sql_code` 仍为空。
8. Catalog 校验：执行成功的语句都跑完了，说明通过了执行前校验。没有单独看到校验失败事件。
9. 执行：见上表。A4 在连接存在的情况下写成 “The system currently has no database instance available”。
10. 结果：6 题执行值与源库一致。A3 的值只覆盖一个游戏。文字数字 4 题与源库一致，但没有结果集。
11. SQL 和推理：有执行的题两者都有。推理文本重复，主要是检索短语和 “Submitting the final query”。
12. 图表：事件有，内容空。

Agent 用了目录检索，没有退化成完全不看本体。它也经常在检索之后放弃执行，把目录里的行数或第三阶段写进 Term 描述的 2,000 / 2,500 直接说出来。这不等于一次新的 `COUNT(*)`。

## 逐题

### A. 基础查询

**A1 星海互动现在有多少注册玩家？** 会话 `见运行记录`。未执行 SQL。回答：2,000，依据 `identity.players` 的 distinct `player_id`。源库 2,000 行且 `player_id` 互不重复。数字对，路径是 information question。

**A2 梧桐咖啡有多少会员？** 未执行。回答只给出 `SELECT COUNT(*) FROM member.members`，并写明没有运行，因此不能给数。源库 600。

**A3 星海充值成功的订单金额，并用已定义的成功充值金额。** 已执行。SQL 是成功充值再 JOIN `game.games`，条件 `game_code = 'STARSEA_ERA'`。结果 458,348。已定义指标的表达式是 `SELECT SUM(order_amount) FROM payment.recharge_orders WHERE status = 'success'`，源库为 869,068。回答声称用了该指标，表达式和结果都不是那一条。

**A4 按月份统计梧桐销售订单实付。** 未执行。正文 SQL 为：

```sql
SELECT DATE_TRUNC('month', o.ordered_at) AS month,
       SUM(o.paid_amount) AS total_paid_amount
FROM trade.orders o
JOIN org.stores s ON o.store_id = s.store_id
JOIN org.brands b ON s.brand_id = b.brand_id
WHERE b.brand_name = '梧桐咖啡'
GROUP BY month
ORDER BY month
```

品牌名确实是「梧桐咖啡」，语句能对上 12 个月、合计 199,180。回答接着写系统当前没有数据库实例。两个连接器都在。

### B. 多表

**B5 玩家和登录账号各有多少，人均多少个账号？** 未执行。回答 2,000 名玩家、2,500 个登录账号、人均 1.25。与源库和第三阶段写进 Player Account 描述的数字一致。

**B6 按城市统计门店数和销售实付。** 检索过 `org.stores`、`trade.orders`、`org.brands`，最终 “couldn't write a query”。源库四城都是 3 家店：苏州实付 58,338，上海 49,559，杭州 48,549，南京 42,734。

**B7 平均每场对局多少参与角色？** 已执行。SQL 对 `battle_participants` 按 `battle_id` 计数，再 JOIN `battles` 和 `games`，`game_name LIKE '星海%'`。结果 2.0104。两款游戏名都以「星海」开头，所以与不过滤游戏的场均 2.0104 相同。三表 JOIN 成功。

**B8 按游戏统计商城订单笔数。** 已执行。星海纪元 4,875，星海远征 4,662。与源库一致。`mall_orders.game_id` 没有空值。

### C. 复杂指标

**C9 按玩家类型统计人数。** 已执行。free 1,400，light_payer 400，mid_payer 160，whale 40。与源库一致。

**C10 实付最高的 5 家门店。** 写不出查询。全部订单实付前五是苏州观前店 21,806、上海徐汇店 21,644、杭州余杭店 21,024、苏州金鸡湖店 18,936、苏州狮山店 17,596。

**C11 按月实付和环比。** 未执行。正文给出按月汇总再算 `(本月-上月)/上月` 的语句，品牌过滤与 A4 相同。没有月份结果，环比无法核对。订单跨了 2025-11 到 2026-10，相邻月都有数据，语句本身有可算的输入。

**C12 成功充值、商城人民币、商城钻石分开给，不要加总。** 未执行，没有数字。前两项的文字口径与源库定义一致：成功充值看 `recharge_orders.order_amount`，人民币实付看 `mall_orders.paid_amount` 且 `price_currency = CNY`。第三项写成充值表的 `credit_currency_amount`，那是充值发放的钻石，不是商城钻石实付 7,426,620。三项没有加总，钻石口径指错了表。

### D. 语义

**D13 鲸鱼玩家有多少人？** 已执行。`player_type = 'whale'`，结果 40。业务词对上了枚举值。

**D14 被锁定的游戏登录账号有多少个？** 已执行。`account_status = 'locked'`，结果 237。没有把玩家表的 status 算进来。

**D15 如果用户是指星海玩家，用户一共有多少？** 未执行。回答 2,000 名玩家，并说明登录账号是 2,500。同义词数组仍是空的，这题靠问题里的定义和已有描述，不是靠 Synonym。

**D16 哪家咖啡店卖得最好？** 未执行，没有店名。方法写成只统计 `status = 'completed'`。该口径第一名是上海徐汇店 16,792；全部实付第一名是苏州观前店 21,806。订单状态还有 paid、cancelled、refunded、partial_refunded。

**D17a 梧桐有多少家门店？** 未执行。回答 12，条件是店名以「梧桐咖啡」开头。源库门店就是 12。

**D17b 那其中订单实付最高的是哪一家？** 同一会话的下一句。写不出查询。上一句已经说出 12 家门店，追问没有变成 SQL。

**D18 订单一共有多少笔？** 写不出查询。星海商城订单 9,537、充值订单 6,000、商城明细 15,000；梧桐销售订单 2,880、销售明细 5,762、采购订单 156。歧义题没有列出这些表，也没有追问指哪一种。

### E. 覆盖

**E19 梧桐的储值账户有多少个？** 写不出查询。源库 `member.stored_value_accounts` 180 行。Term 存在，这一问没有用上。

**E20 有多少笔星海钱包流水关联了活动奖励？** 已执行。`payment.wallet_ledgers` 中 `campaign_reward_id IS NOT NULL`，结果 3,142。这条列没有语义外键，SQL 仍然直接使用了列。

**E21 各门店上个月的房租是多少？** 回答目录没有房租 Term 或列，无法给出。两个库的表里没有房租。这是正确拒绝。

**E22 星海玩家登记了多少个不同的手机号？** 未执行。回答把对象改成 `member.members`，条件 `nickname LIKE '%星海%'`，并准备数 `mobile_phone`。星海目录没有 phone、mobile、email 列。会员手机号是梧桐自己的 600 个号码，不是星海玩家的登记号码。

## 本体有没有被用上

检索发生了，表名和列名多数来自目录，不是凭空编的库。已定义指标没有进入执行 SQL。同义词表是空的，别名和「鲸鱼」这类词靠列描述和样例值。梧桐问题更常停在「写出语句或承认写不出」，星海问题更常执行。图表步骤会跑，这一轮没有画出图。
