# 本体质量与人工修正

评估时间 2026-11-26 00:35（UTC+8）前后。下面 11 个 Term 都先读了当前描述、同义词和认证状态，再决定改不改。同义词单独 `PATCH` 只送 `synonyms` 时返回 422，`detail` 为 `No Term fields to update`。梧桐 Order 的同义词在这次调用后仍是空数组。

认证只打在核对过的描述和一条指标上。名称都没有认证，所以这些 Term 的汇总状态是 `partial`。登录账号那个 Term 的名称继续不认证，因为它和玩家 Term 都叫账户。

## 十一个 Term

| Term | 表 | 修正前 | 问题 | 这次做了什么 |
| --- | --- | --- | --- | --- |
| Player Account | `identity.player_accounts` | 第三阶段已写明一对多，描述已认证，名称未认证 | 名称和玩家 Term 冲突。`player_id` 的唯一性来自抽样，全表是 2,500 行、2,000 个玩家 | 保持原描述，不认证名称 |
| Player Account（带库表限定） | `identity.players` | “Represents a player's account and profile in the system.” | 把玩家写成账户，和登录账号混淆。同义词为空 | 改成：一行一个 `player_id`，`player_type` 是 free / light_payer / mid_payer / whale，不是登录账号表。描述已认证 |
| Mall Order | `mall.mall_orders` | “Represents a single order within a mall commerce system.” | `paid_amount` 不写货币。源库人民币 272,294（2,716 笔），钻石 7,426,620（6,821 笔） | Term 描述写明两种货币不能相加，并认证描述。列属性 Paid Amount 同步改写并认证 |
| Recharge Order | `payment.recharge_orders` | 泛化为一条充值记录 | 描述没有状态口径。指标表达式是对的，原先未认证 | Term 描述未改。指标 Successful Recharge Order Amount 认证为 true，表达式仍是 `SUM(order_amount)` 且 `status = 'success'` |
| Wallet Ledger Entry | `payment.wallet_ledgers` | 泛化为钱包里的一条流水 | `campaign_reward_id` 有 3,142 个非空值、物理外键和目标 Concept key，但没有语义边 | 没有写接口可补边，未改 |
| Wallet | `payment.wallets` | 描述为空 | 容易和玩家或储值账户并成一个实体 | 写明本次核对是 2,000 个钱包、2,000 个不同 `player_id`，余额不是人民币销售收入。描述已认证 |
| Battle Participant | `game.battle_participants` | 描述覆盖了阵营、结果和伤害 | 复合主键，没有 Concept key。表被标成 junction，但带伤害等载荷，生成不出桥接 SQL | 描述与列一致，未把它认证成桥接表 |
| Member Account | `member.members` | “Represents a user account in the system” | 太泛，第五阶段曾把星海玩家指到这张表。昵称 600 人只有 24 个不同值 | 写明这是梧桐会员、手机号属于会员、星海玩家没有手机号列、昵称不是主键。描述已认证 |
| Stored Value Account | `member.stored_value_accounts` | 只说有余额和创建信息 | 第五阶段问「有多少个」时写不出查询。实际 180 个账户、180 个会员，会员总共 600 | 写明表名、180/600 和「余额不是订单实付」。描述已认证 |
| Brand | `org.brands` | 描述为空 | 只有一行，品牌名是梧桐咖啡 | 写明这一行。描述已认证 |
| Order | `trade.orders` | 描述为空 | 名称 Order 和星海商城订单、充值订单撞字。实付是人民币，2,880 笔合计 199,180 | 写明这是梧桐销售订单，不是商城订单也不是充值订单。描述已认证，名称不认证 |

## 主动对过的八类问题

1. 错误映射：商城 `paid_amount` 的旧描述只有样例 0、120、1360，不提货币。列属性已改。向量文本仍是旧描述，见下一节。
2. 重复概念：两个 Player Account。钱包和玩家是 2,000 对 2,000，仍然是两个 Concept，这样处理是对的，没有合并。
3. 缺失概念：没有跨库的「同一个人」，也没有房租。第五阶段 E21 因此拒绝回答。
4. 关系方向：`wallet_ledgers.campaign_reward_id` 指向活动奖励的物理外键没有变成语义边。方向不是反了，是这条边缺席。
5. 路径不完整：玩家到会员、商城订单到销售订单的路径仍是空数组。
6. 口径冲突：成功充值面额、商城人民币、商城钻石、梧桐销售实付是四套数。指标只覆盖第一套。
7. SQL 属性：表达式与源库 869,068 一致，已经认证。第五阶段第一次提问没有使用这句 SQL。
8. 不合理推断：抽样把登录账号的 `player_id` 标成唯一；带载荷的事实表被标成 junction。这次没有改这些自动标记，因为没有对应的修正接口，重跑编译又会碰到覆盖风险。

## 修正后重新提问

三题都是新会话，不指定 `target_db`。

**指标。** 问「计算 Successful Recharge Order Amount，不要按游戏过滤」。回答复述了目录里的表达式 `SELECT SUM(order_amount) FROM payment.recharge_orders WHERE status = 'success'`，并说明覆盖全部游戏。`sql_code` 仍为空，没有返回 869,068。和第五阶段相比，口径不再被收成单一游戏；执行仍然没有发生。这次提问本身就禁止了按游戏过滤，所以不能把口径变正确单独记成 `certified = true` 的效果。

**储值账户。** 第五阶段写不出查询。这次回答 180，并引用了刚写进描述的「600 名会员里并非人人有账户」。数字与源库一致，仍然没有 SQL。描述更新立刻进了下一问。

**星海玩家手机号。** 第五阶段把问题改写成梧桐会员昵称包含「星海」。这次回答先说明 `identity.players` 没有手机号列。随后它又把会员手机号的目录样例说成去重结果。源库会员手机号去重是 600。样例条数不是全表基数。报告不抄这些样例号码。

## 向量和认证

`vdb.semantic_layer` 里，Mall Order 和 Order 的 Term 文本已经是新描述。商城 Paid Amount 的列属性向量仍是旧句 “records the amount actually paid … sample values including 0, 120, and 1360”。列属性描述的 `PATCH` 更新了目录和认证标记，没有重嵌入。

名称未认证时，描述认证不会把 Term 收成完全认证。Order 这个名字继续有歧义，认证状态保持 `partial` 是符合这次选择的。
