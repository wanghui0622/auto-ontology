# 自动本体生成：过程与已落库结果

盘点时间：2026-11-25 23:00（UTC+8）。接着 `00-environment-inventory.md`，只核对已经跑完的采集和编译。

没有调用 `POST /api/semantic-compilation/reset`，没有重新抽取，没有改术语、关系或 SQL。采集进程从 2026-11-23 15:10 起一直在跑，标准输出没有留在磁盘上，所以各阶段的日志计数行无法回放。`semantic_compilation_history` 只存开始时间、结束时间和成败，不存阶段计数。下面的数字都来自目录库和两个业务库的只读核对；阶段顺序来自当前版本实际调用的函数，用来解释这些行是哪一步写下的。

最近一次编译是 2026-11-25 15:53（UTC+8）成功，耗时约 215 秒。在此之前还有 5 次成功，没有失败记录。术语已经覆盖全部 71 张表，后一次编译不会再为这些表重新生成 Term。

## 1. 结论

自动完成并且能对上源库的部分：schema、表、列、主键、外键、列样本、键列的去重取值、表/列向量、每张表一个 Term、非外键列的 Column Attribute 和描述、以及与物理外键一一对应的 120 条语义外键。这 120 条边全部指向声明的目标列，抽查全部外键的非空值都没有孤儿行。

没有自动完成的部分：同义词、跨表 Concept 合并、Term Family、指标 SQL、桥表 SQL Attribute、PII 标签、查询血缘、表级中文注释、认证。语义外键里没有一条是「没有物理外键、只靠列名或取值推断」出来的。

有一条真实外键没有进入语义图：`payment.wallet_ledgers.campaign_reward_id`。它有 3,142 个非空值、对奖励表零孤儿，但被收成了列属性，后续编译会跳过已经有属性的列，所以这条边现在不会自己补上。

## 2. 实际流水线

采集和编译是两条调度。编译开关打开后，采集服务启动时先跑目录抽取，再跑语义编译；之后约每 24 小时各跑一次。两个库都在这次调度范围内。

目录抽取对每个连接依次做：

1. 读表、列、视图、主键、外键，以及该连接器能提供的查询文本。
2. 写入目录。
3. PII 分类。开关关闭时整段跳过。
4. 为表和列生成向量，写入 `vdb.data_objects_layer`。

语义编译对每个库依次做：

1. 还没有 Term 的表：剖析样本、识别外键角色、写 Term 和列属性、写表/列向量。
2. Term Family（同一 schema 里的前缀孪生表）。
3. Concept 合并（同一实体拆在多张表）。
4. 语义外键。先接已声明的外键，再对没有声明外键的列做取值比对。
5. 没接上的疑似外键列，改挂成 Column Attribute。
6. 从已入库的查询历史建议 SqlAttribute。
7. 纯外键桥表的 JOIN SQL。
8. 给 Column Attribute 写描述，并写入 `vdb.semantic_layer`。

跨库边在语义外键的写入点被拒绝。这次目录里跨库外键和跨库语义外键都是 0，和这条规则一致。

## 3. 目录采集

| 环节 | 结果 | 证据 |
| --- | --- | --- |
| Schema / 表 / 列 | 星海 6 / 45 / 406，梧桐 6 / 26 / 180。与源库 `pg_class` 一致 | 目录 `catalog_*` 与源库计数相同 |
| 主键 | 71 / 71 张表都有主键 | 源库每种 schema 的主键个数与表数相同 |
| 外键 | 121 条，与源库 84 + 37 条约束一致。全部 `convalidated = true` | 见下一节孤儿检查 |
| 视图 | 0 | 源库也没有视图或物化视图。不是漏采 |
| 查询历史 | `sql_query` 为 0 | PostgreSQL 连接器读的是 `pg_stat_activity` 里最近 24 小时的语句，不是历史仓库。两个库都没有 `pg_stat_statements` |
| 列样本 | 226 列有 `sample_values` | 时间类列 170 个，样本全空。日期列按实现不进入样本剖析 |
| 键列去重值 | 232 列有 `distinct_values` | 开关 Distinct Value Probing 为开，会到源库做有界 `DISTINCT` |
| 唯一性标记 | 有 `is_unique` 列 | 这是样本比例，不是全表约束。见 3.1 |
| PII | 未跑 | 开关为关。`pii_processed` 全 false，Tag 为 0 |
| 表/列向量 | 657 / 657 | `vdb.data_objects_layer`：406+180 列，45+26 表，embedding 无空值 |
| 表注释 | 没进目录 | 源库 71 张表都有中文注释，目录表描述 71 条全空 |
| 列注释 | 没原样保留 | 抽查的源库中文注释和目录英文描述都不同。描述是后面语义阶段生成的 |

### 3.1 样本唯一性和全表不一致

`identity.player_accounts.player_id` 在目录里 `is_unique = true`、`distinct_ratio = 1.0`。全表是 2,500 行、2,000 个不同的 `player_id`，一个玩家可以有多个账号。唯一性标记来自采样，不能当成全表键。

同一标记下，另外两张表的全表计数是：

| 列 | 全表 | 目录标记 |
| --- | --- | --- |
| `payment.wallets.player_id` | 2,000 行，2,000 个玩家 | `is_unique`，与全表一致 |
| `game.character_attributes.character_id` | 2,500 行，2,500 个角色；角色表共 3,000 行 | 属性表内部唯一，但不是每个角色都有属性行 |
| `identity.player_devices` | 2,000 行，2,000 个玩家，2,000 个 `device_id` | `device_id` 是这张表自己的标识，没有被当成外键 |

## 4. 自动语义发现

### 4.1 Term

71 个 Term，`source = semantic`，每张表恰好一个，没有未映射的表，也没有一个 Term 覆盖多张表。57 个有英文描述，14 个描述为空（名单见环境盘点）。描述不引用样本，也没有括号缩写。

同义词 71 条都是空数组。生成器只从描述里的括号缩写提取同义词，例如 “business unit (BU)”。现有描述里没有这种片段，所以同义词步骤没有产出，不是同义词功能没执行。

命名已经撞车：`identity.player_accounts` 的 Term 叫 `Player Account`，`identity.players` 的 Term 叫 `Player Account (starsea_gaming.identity.players)`。玩家和登录账号不是同一粒度（2,000 个玩家、2,500 个账号），系统没有把它们合成一个 Concept，但名字几乎一样。

### 4.2 相同实体

Concept 也是 71 个，和 Term 一一对应。Concept 合并数为 0 是结果，不是没跑：合并要求同一 Term Family 或两边都没有 Family、双方都有单列键、键之间有声明外键或同名、两边的最低去重值互相包含至少 90%，并且 JOIN 能返回行，最后还要模型确认这是同一实体而不是共享 id 的两件事。

这次没有合并，和数据是对得上的：

- 账号对玩家是一对多，不该并。
- 角色属性只覆盖 2,500 / 3,000 个角色，反向包含不够，不该并。
- 钱包和玩家在 `player_id` 上是 2,000 对 2,000。系统仍然保持 `Wallet` 和玩家 Term 两个 Concept。共享一个唯一外键不等于两张表是同一个业务对象。

Term Family 为 0。检测器找的是同一 schema 里成对的前缀副本（例如 `OLD_` / `NEW_`），并且要有足够多的孪生表。这两个库没有这种副本。

### 4.3 列如何挂到概念上

466 个 Column Attribute，全部 `source = semantic`，全部有描述。466 列有目录列描述，和属性数相同。另外 120 列没有属性，它们是语义外键列：引用别人的键，不做成这张表自己的属性。

主键列则挂在本表 Concept 的 Concept Key 上。71 个 Concept 里 68 个有键。没有键的三个都是复合主键，实现只为单列键建 Concept Key：

| 表 | 主键 |
| --- | --- |
| `game.battle_participants` | `battle_id`, `character_id` |
| `identity.player_tag_relations` | `player_id`, `tag_id` |
| `marketing.campaign_channels` | `campaign_id`, `marketing_channel_id` |

42 / 466 条属性描述写明了 sample。例如品类代码提到 `ROOT`、`GROWTH`、`COSMETIC`。其余描述没有写出样本，也没有写 “inferred”。时间列因为没有样本，描述无法引用真实取值。

源库中文注释没有成为描述正文。上一份盘点里，`player_type` 的中文注释被换成了根据样本改写的英文句子。

## 5. 关系是不是有数据依据

### 5.1 语义外键

120 条语义外键全部 `use_in_join_paths = true`。每一条的目标列都等于对应物理外键的目标列，目标不一致的条数是 0。没有物理外键、只靠推断写成的语义外键是 0。

因此这 120 条不是列名猜测。它们复用了数据库里已经声明并校验过的外键。

对全部 121 条物理外键做了只读孤儿检查：非空值在目标表找不到的行数都是 0。

其中一条声明了、也校验了，但当前没有事实：`marketing.campaign_rewards.game_item_id` 指向 `game.game_items`，3,142 行全部为 NULL。语义图里仍有这条边（同时还有商城发货、商品明细上同名的 `game_item_id` 边）。关系在结构上成立，奖励表这条路径上没有实际取值。

名字像标识、但正确地没有被收成关系的例子：`identity.player_devices.device_id`。它不是主键，也不是外键，全表 2,000 个值都不同，目录把它留在 Device 的列属性里。

### 5.2 没有进入语义图的那条外键

`payment.wallet_ledgers.campaign_reward_id` → `marketing.campaign_rewards.campaign_reward_id`：

| 检查 | 结果 |
| --- | --- |
| 源库约束 | 有，已校验 |
| 非空值 | 3,142 / 20,001 行 |
| 不同奖励 id | 3,142 |
| 孤儿行 | 0 |
| 目录物理外键 | 有 |
| 目标 Concept Key | `Campaign Reward.campaign_reward_id` 存在 |
| 语义外键 | 无 |
| 现有形态 | Column Attribute `campaignRewardId`，描述是 “identifies the campaign reward associated with the ledger entry.” |
| 探索图 | 120 条边，与语义外键数相同，不含这条 |

编译只对「既没有语义外键、也没有列属性」的列再解析外键。这列已经有属性，所以今天 15:53 那次成功编译也不会把它补成边。进程日志没有保留，第一次拒绝的原因无法从目录还原。能确定的是：数据关系存在，语义图缺这一跳。不重置编译的前提下，要补上它得先卸掉这个列属性，再让外键解析重跑。本阶段没有做这个修改。

### 5.3 桥表

编译用两条不同的规则，结果也不同。

宽表规则：列数大于 2、模型认为是 junction、并且至少有两个外键角色，就置 `is_junction_table`。这个标记只加不删。当前有 10 张表被标上。

桥表 SQL 规则更严：每一列都必须是外键，至少两列，而且还不能已经有 Column Attribute。10 张表全部有业务列或审计列，因此全部带着列属性，没有一张能进入 SQL 生成。`sql_attribute` 仍是 0。

| 表 | 列 / 外键 | 非外键列 | 判断 |
| --- | --- | --- | --- |
| `battle_participants` | 7 / 2 | `side`, `result`, `damage_dealt`, 审计列 | 复合主键关联，还带对局结果。标记接近桥，但不是纯外键表 |
| `player_tag_relations` | 6 / 2 | `tagged_at`, `tagged_by`, 审计列 | 同上 |
| `campaign_channels` | 5 / 2 | `placement_note`, 审计列 | 同上 |
| `campaign_participations` | 10 / 4 | 参与状态、转化时间、自有主键 | 参与事实表，不是桥 |
| `player_attributions` | 9 / 3 | 归因类型、模型、时间 | 归因事实表 |
| `ticket_assignments` | 8 / 2 | 分派原因和时间 | 分派记录 |
| `platform_stores` | 6 / 2 | 外部门店编码、状态 | 外卖店铺实体 |
| `purchase_order_items` | 7 / 2 | 数量、单价、行金额 | 采购明细 |
| `stock_wastes` | 7 / 2 | 数量、原因、时间 | 报损事实 |
| `store_inventories` | 5 / 2 | 库存数量 | 库存快照 |

前三张没有 Concept Key，因为主键是复合的。后七张被标成 junction，业务上是明细或事实。标记没有人工改过。

## 6. 指标 SQL 和列描述

SqlAttribute 为 0 有两个独立原因，都对得上实现：

1. 查询历史建议器只读已经入库、并挂到表上的 SQL。`sql_query` 为 0，没有表达式可以评分，也不会送给模型命名。
2. 桥表 SQL 要求纯外键表。第 5.3 节的 10 张表都不合格，所以也没有写出 `source = bridgeTable` 的属性。

因此这一轮编译没有生成充值金额、商城 GMV、储值余额或同比。列描述阶段跑完了：466 个属性都有描述，语义向量当时是 537 条，等于 71 个 Term 加 466 个属性。Concept 本身没有单独的向量标签。后面的管理体验另外手工加了一条充值指标，见第 8 节，那不是编译产物。

## 7. 这一轮自动做完了什么

| 工作 | 是否自动落到当前库 |
| --- | --- |
| 元数据：库、schema、表、列、主键、外键 | 是，与源库一致 |
| 视图 | 源库没有，采集结果也没有 |
| 查询历史 | 否。连接器只看当时的活动语句 |
| 样本和键值探测 | 是。时间列无样本；唯一性是样本比例 |
| PII | 否，开关关闭 |
| 表/列向量 | 是，全覆盖 |
| Term 和描述 | 是，一表一个；14 个描述为空 |
| 同义词 | 执行了，但描述里没有可提取的缩写，结果为空 |
| 跨表同一实体 | 执行了，合并数是 0 |
| 列映射 | 是。非外键列变属性，外键列变语义边 |
| 语义外键 | 120 条，全部有声明外键和零孤儿行 |
| 无约束的推断关系 | 没有产生 |
| 桥表标记 | 10 张，其中多张是事实表 |
| 桥表 / 指标 SQL | 否 |
| 列属性描述 | 是，466 / 466 |
| 人工认证、同义词治理、跨库 Concept | 否 |

不重置编译。重置会重写两个库的语义层，而缺的那条奖励外键也不会在「列上已经有属性」的状态下被自动补上。第 8 节只改了两条已有文本，并新增一条指标。

## 8. 语义模型管理体验

时间：2026-11-25 23:15（UTC+8）。操作走网关 `http://127.0.0.1:3000`，管理员会话。这些就是 Terms、Exploration 页面调用的接口。没有打开浏览器逐页点击，也没有重置编译，没有改关系边。

### 8.1 浏览、搜索和图谱

| 操作 | 结果 |
| --- | --- |
| `GET /api/terms?query=Player` | 200，7 个 Term。`Player Account` 和 `Player Account (starsea_gaming.identity.players)` 同时出现 |
| `query=Order` | 7 个，星海的 Mall Order / Recharge Order 和梧桐的 Order / Purchase Order 混在同一个名称列表里 |
| `query=Member` | `Member Account`、`Membership Tier` |
| `POST /api/search/global-search`，`player account` | 200。先命中登录账号 Term，再命中 `player_accounts` 表，再命中玩家 Term。同义词都是空数组 |
| `GET /api/exploration/graph` | 71 个表节点，120 条边。边带 `via_foreign_key: true`，类型 `FOREIGN_KEY`。节点分属两个库：45 和 26 |
| `GET /api/exploration/semantic-graph` | 71 个 Term 节点，163 条边。119 条同时标了 `HAS_ATTRIBUTE`、`REPRESENTS`、`SEMANTIC_FK`，44 条只有 `SEMANTIC_FK`。节点载荷没有库名字段 |

表详情 `GET /api/exploration/tables/{id}/details` 返回挂到这张表上的 Term，以及引用它的已存查询。三张表的查询列表都是空的，和 `sql_query = 0` 一致。例如 `mall.mall_orders` 挂着 Mall Order（代表这张表），另外 Character、Game、玩家 Term 通过语义外键碰到它。这是「谁碰过这张表」，不是列级血缘，也不是生成这条 Term 的模型调用记录。

Term 之间的路径是 `GET /api/exploration/terms/{id}/path/{other}`：

| 路径 | 跳数 | 实际返回的链 |
| --- | ---: | --- |
| 玩家 Term → Mall Order | 4 | 玩家 Term `PROPERTY_OF` Player ID 属性 → `SEMANTIC_FK` `mall_orders.player_id` → 表 `mall_orders` `REPRESENTS` Mall Order |
| 玩家 Term → 登录账号 Term | 4 | 同样走到 `player_accounts.player_id`，再 `REPRESENTS` Player Account |
| 会员 Term ↔ 玩家 Term | 0 | 两个方向都是空 |

库内关系可以沿语义外键走通。两个库之间没有路径。

关系维护没有写接口。`PATCH /api/exploration/edges` 返回 405，`POST /api/semantic-fks` 返回 404。语义外键只能读，不能在这次体验里改方向或断开。

### 8.2 五个概念

| 角色 | Term | 表 | 业务含义 | 列属性 | 关系 | SQL Attribute | 认证 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 核心实体 | `Player Account (starsea_gaming.identity.players)` | `identity.players` | 玩家本人。2,000 行。描述仍是 “a player's account and profile”，和登录账号撞名 | 10 个，含 `player_id`、`player_type`、`nickname`、`vip_level` | `related_terms` 27 个，包括角色、商城订单、充值订单、钱包、工单 | 无 | `pending` |
| 业务指标 | `Recharge Order` | `payment.recharge_orders` | 充值订单。`order_amount` 是标价，`credit_currency_amount` 是钻石 | 10 个，含金额、状态、币种代码 | 连到玩家、支付流水、商城订单、活动参与 | 本阶段新增 1 条，见下 | 指标未认证；Term 仍是 `pending` |
| 跨表实体 | `Mall Order` | `mall.mall_orders` | 商城订单。带 `paid_amount`、`price_currency`、`status` | 11 个。`player_id` 不在属性里，它是语义外键 | 路径能到玩家；还连到订单明细、退款、钱包流水、工单 | 无 | `pending` |
| 歧义概念 | `Player Account` | `identity.player_accounts` | 登录账号。2,500 行、2,000 个不同 `player_id`，一个玩家可以有多个账号 | 5 个：账号 id、名称、状态、两个时间。`player_id` 不在属性里 | 路径经 `player_id` 连到玩家 Term，也连到 Game | 无 | 描述已认证，名称没有，汇总为 `partial` |
| 跨库候选 | `Member Account` | `member.members` | 咖啡会员。600 行，有 `mobile_phone` 和 `nickname` | 6 个，含手机号 | 只连梧桐自己的订单、储值、积分、等级、门店 | 无 | `pending` |

跨库限制可以现在写死：会员和玩家没有共同键，路径长度为 0，也没有接口能手工补一条跨库语义外键。写入函数会拒绝跨库边。手机号只存在于梧桐；星海没有对应列。要关联它们，得先在数据里放一个两边都有的标识，或者把数据收进同一个可 JOIN 的库。把两次查询的结果拼在一起，不是这里的关系。

`nickname` 在玩家和会员上各有一列，搜索和图谱都没有因此把两个人合成一个 Concept。

### 8.3 实际改过的三处

改之前都先读了原文。

1. 登录账号 Term 的描述原来是空的。`PATCH /api/terms/{id}` 写入：一个玩家可以对应多个登录账号，`player_id` 在这张表上不是唯一键。同时 `description_certified: true`。回读一致。`name_certified` 仍是 false，因为名字和玩家 Term 冲突，不该认证。汇总状态变成 `partial`。`modified` 已写入。

2. 同义词写不进去。请求体只有 `synonyms` 时，`PATCH` 返回 422，`No Term fields to update`。回读仍是 `[]`，描述没被清掉。`TermUpdate` 只有名称、描述、两个认证旗标和 owner。Terms 页面的 Synonyms 区块没有 `editable`。同义词能被搜索使用，但当前界面和公开写接口都不能改。

3. 列属性 `Account Status` 的描述原来是 “operational state … active or locked”。改成说明它只表示账号是否锁定，付费分层在 `identity.players.player_type`。回读是新句子，属性自己的 `modified` 已写入，认证仍是 false。

向量：

| 修改 | 向量文本 |
| --- | --- |
| Term 描述 | 更新了。改前是 `Term: Player Account.`，改后带上新描述 |
| 列属性描述 | 没有更新。`Account Status` 的向量仍是旧句 “permissible values like active or locked”，用的是列描述和样本，不是刚保存的属性描述 |

所以「改完会重新嵌入」只对 Term 的名称和描述成立。只改列属性描述不会刷新语义向量。属性描述的实现也写明了这一点：嵌入内容是列描述，不是属性描述。

### 8.4 指标

`POST /api/sql-attributes/validate` 对下面这条返回 `valid: true`：

```sql
SELECT SUM(order_amount) FROM payment.recharge_orders WHERE status = 'success'
```

随后 `POST /api/sql-attributes` 返回 201，挂在 Recharge Order 上，`source = manual`，id `75f91ed0-faef-48ba-98fa-6f79b1e963ad`。名称是 Successful Recharge Order Amount。`PATCH` 只改了描述，回读时 SQL 没变，符合「PATCH 不改表达式」。语义向量里已经有这条 SqlAttribute，文本含名称、描述、Term 和 SQL。它没有认证。

源库只读汇总，用来核对这条定义指的是哪一堆数，不是 Chat 的回答：`success` 4,041 单，`order_amount` 合计 869,068。`failed` 952 单、`paying` 526 单、`closed` 340 单、`refunded` 141 单都不在这条里。这是充值订单标价，不是支付流水的实收，也不是钻石 `credit_currency_amount`。

`GET /api/terms/{recharge_id}/sql-attributes` 现在 `total = 1`。其他四个重点 Term 仍是 0。

### 8.5 编译会不会盖掉人工修改

没有触发编译，也没有调用 reset。

日常编译只处理还没有 Term 的表。登录账号和充值订单已经有 Term，下一次约 24 小时的增量编译不会重写它们，因此刚才的描述和手工指标会留着。

如果某张表被重新送进 Term 生成，`upsert_table_term` 会把描述和同义词直接写成这次生成的值，不看 `description_certified`，也不看 `modified`。列属性描述则只填空白，已经有文字的不会被盖掉。reset 会先删掉语义层再重来，手工 Term 描述和这条手工指标都不会被当作受保护的编辑留下来。

所以：增量编译保留这次修改；整库重编译不保证保留。本阶段不用重编译去证明后一种情况。
