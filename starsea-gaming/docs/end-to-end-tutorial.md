# 星海互动 × Auto-Ontology：端到端教学

审核稿。按本文讲完一遍，就是从「业务库已经建好」走到「用业务语言提问，并对照金标准判断答案」的完整路径。教学视频按第 8 节分镜再拍，本文审核通过之前不录。

实例核对时间：2026-11-23。数字来自当时正在运行的本机目录库，不是示意图。

## 1. 这一课讲什么

听众应能独立讲清三件事：

1. 星海互动的业务对象是什么，哪些金额不能加在一起。
2. Auto-Ontology 怎样只读接入这套库，抽出表、列和外键。
3. 语义层编译之后，怎样在界面里读术语，并向 Chat 提一个能被金标准检验的问题。

本课使用界面，不使用 MCP。MCP 只能读，不能建连接，也不能打开语义编译。

课上不要手工新建 Term、Relationship 或 SQL Attribute。这条示范的重点是自动发现，不是手工搭本体。

## 2. 开场要讲的业务

星海互动运营两款手游：

| 代码 | 名称 | 品类 |
|---|---|---|
| `STARSEA_ERA` | 星海纪元 | 幻想 MMORPG |
| `STARSEA_EXPEDITION` | 星海远征 | 策略 |

商业模式是免费游玩、虚拟货币充值、道具商城、活动运营和广告获客。数据窗口大约是 2025-11-22 到 2026-11-22（UTC）。

主链路：

```text
推广曝光 → 注册 → 游戏账号 / 角色 → 登录与对局
        → 充值 → 钱包入账 → 商城购买 → 活动
        → 异常时工单（可挂充值单、商城单或角色）
```

六个 Schema，各自只管一件事：

| Schema | 管什么 | 表数（已入库） |
|---|---|---:|
| `identity` | 玩家、账号、设备、标签 | 6 |
| `game` | 游戏、区服、角色、会话、任务、战斗 | 11 |
| `mall` | 商品、商城订单、退款、发货 | 7 |
| `payment` | 充值、支付流水、钱包、账本 | 7 |
| `support` | 坐席、工单、满意度 | 7 |
| `marketing` | 渠道、活动、花费、归因 | 7 |

跨域枢纽是 `identity.players.player_id`。玩家、游戏账号、角色不是同一个东西。支付渠道和推广渠道也不是同一个东西。

讲金额时停一下，把这五句话写在旁边：

| 说法 | 看哪里 | 不要把它当成 |
|---|---|---|
| 充值成功金额 | `payment.recharge_orders.order_amount`，且成功 | 渠道实收、商城 GMV |
| 渠道实收 | `payment.payment_transactions.paid_amount` | 套餐标价 |
| 商城 GMV | `mall.mall_orders.paid_amount`，还要分 CNY 和 DIAMOND | 充值收入 |
| 钱包余额 / 流水 | `wallets.balance`、`wallet_ledgers` | 人民币收入 |
| 广告花费 | `marketing.ad_costs.cost_amount` | 玩家付费 |

钻石和人民币不能相加。归因必须说明是 `first_touch`、`last_touch` 还是 `campaign_conversion`。

更全的口径在 `metric-definitions.md`，题目在 `analysis-questions.md`。

## 3. 台上有两套系统

不要把它们接错。

| | Auto-Ontology（本体与问答） | 星海业务库 |
|---|---|---|
| 作用 | 目录、语义层、Chat | 被分析的业务数据 |
| 本机入口 | 浏览器 http://localhost:3000 | PostgreSQL `127.0.0.1:5433` |
| 库名 | 目录库 `auto_ontology`（端口 5432） | `starsea_gaming` |
| 账号 | 根目录 `.env` 里的管理员 | 只读用户 `starsea_readonly` |

Auto Ontology 按上游单机方式用 Docker Compose 启动，端口就是仓库默认值：

| 服务 | 本机地址 |
|---|---|
| 界面（只打开这个） | http://localhost:3000 |
| API | http://localhost:3001 |
| 采集 | http://localhost:3002 |

浏览器只开 3000。3001 是 API，给容器和健康检查用，不在浏览器里打开。网页容器访问 API 用 `http://auto-ontology:3001`，不要在 `.env` 里把 `PYTHON_API_URL` 改到别的端口。

管理员邮箱和密码只放在根目录 `.env` 的 `AUTO_ONTOLOGY_ADMIN_EMAIL`、`AUTO_ONTOLOGY_ADMIN_PASSWORD`。连接参数和只读账号见 `auto-ontology-connection.md`。教学文档不复制口令。

## 4. 开讲时系统已经停在哪

2026-11-23 核对目录库 `auto_ontology` 的结果：

| 检查 | 结果 |
|---|---|
| 已接入的数据库 | 只有 `starsea_gaming`，并且已经 pull 过 |
| Schema / 表 / 列 / 外键 | 6 / 45 / 406 / 84 |
| Term、Concept、语义外键、SQL Attribute | 全部是 0 |
| 语义编译历史 | 空，从来没有跑过 |
| 目录里的表、列 description | 全部为空 |

源库里能读到中文 COMMENT（例如 `game.missions` 是「游戏任务定义」）。这些句子还没有出现在 Auto-Ontology 目录的 description 里。讲课时刻意点出这一点：当前自动发现能依靠的是表名、列名、类型、主键和外键，不能假设 COMMENT 已经变成术语说明。

因此这一课的前半是「回看已经完成的接入和目录」，后半是「当场打开语义编译，再提问」。后半还差一个前提：根目录 `.env` 里的 `DEFAULT_MODELS_API_KEY` 仍是示例占位符。不换成可用的 NVIDIA API Key，编译和 Chat 都不会产生术语或答案。换钥匙后需要重启后端和 ingestion，再打开编译开关。

## 5. 演示顺序

左侧导航就是路线。设置在齿轮里。

| 幕 | 去哪里 | 观众应看到 |
|---|---|---|
| 1 | 终端 | 界面、后端、ingestion、两个 Postgres 都在 |
| 2 | http://localhost:3000 | 登录后落在 Chat |
| 3 | Settings → Connections | 已有 `starsea_gaming`；空状态截图已过时 |
| 4 | Data | 六个 Schema、45 张表、外键 |
| 5 | Settings → Semantic Compilation | 打开编译，等到成功 |
| 6 | Terms、Exploration | 出现玩家、订单、工单等术语和关系 |
| 7 | Chat | 五道题的 SQL 和数字能对上第 7 节 |

每一幕先说「这一幕证明什么」，再操作，最后停在验收句子上。不要连续点击把画面闪过去。

## 6. 各幕怎么讲

### 第 1 幕：确认两边都活着

证明：本体程序和业务库是分开的，而且都已经起来。

在仓库根目录看 Compose 状态即可，预期是：

- `docker compose ps` 里网页、API、采集、`postgres` 都是 running
- 容器 `starsea-gaming-postgres` 映射 5433 且 healthy

口播一句：5432 是 Auto-Ontology 自己的目录库，5433 才是星海。只读账号连的是 5433。

### 第 2 幕：登录

证明：后面的页面都在登录会话里，浏览器不直接打 3001。

打开 http://localhost:3000 ，用 `.env` 里的管理员登录。首页会转到 `/chat`。左侧应有 Chat、Discovery、Glossary、Analysis、Exploration、Data；管理员还能看到 Analytics 和齿轮里的 Settings。

如果登录失败，先看 `auto-ontology-frontend` 是否真在 3000。3001 是 API，不是登录页。

### 第 3 幕：连接

证明：Auto-Ontology 只用只读账号看见业务库，不把业务数据抄进目录库。

当前连接已经建好，目录里能看到 `starsea_gaming`。课堂上打开 **Settings → Connections**，点开这条连接，核对：

| 字段 | 值 |
|---|---|
| 类型 | PostgreSQL |
| Host | `127.0.0.1` |
| Port | `5433` |
| User | `starsea_readonly` |
| Database | `starsea_gaming` |

密码不在画面上复述。需要重做时：Create New Connection → PostgreSQL → 填上表 → **Test Connection** → **Create**。Postgres 的测试结果里 schema 列表可能是空的，这不表示失败；保存后由抽取扫描非系统 Schema。不要改用灌数账号 `starsea`。不要同时再配一份 `CONNECTION_STRINGS`，否则抽取会改走环境变量，和界面里这条连接分叉。

`docs/tutorial-assets/01-connections-empty.png` 是连接创建之前的空页面，不能当作现在的画面。

### 第 4 幕：在 Data 里核对物理目录

证明：抽取到的是六个业务域的 45 张表，不是把整台 Postgres 都扫进来。

打开 **Data**。展开 `starsea_gaming`，六个 Schema 的表数应是 6、11、7、7、7、7。点开这些表，让观众看到主键和外键，而不是只看见表名：

- `identity.players`
- `game.characters`（`player_id` 指向玩家）
- `payment.recharge_orders` 与 `payment.payment_transactions`
- `mall.mall_orders`
- `marketing.player_attributions`（里面有 `attribution_type`）
- `support.tickets`

停在一列金额上，重复第 2 节那句「充值成功金额不是商城 GMV」。此刻术语页还是空的，这是预期：目录有了，语义层还没有。

也可以顺口说目录 description 是空的，源库 COMMENT 还没进到这里。

### 第 5 幕：打开语义编译

证明：术语不是手填的。打开开关后，ingestion 会为已连接的库编译语义层。

先确认 `DEFAULT_MODELS_API_KEY` 已换成可用钥匙，并且后端与 ingestion 已用新环境重启。钥匙仍是占位符时，不要在课堂上打开开关，否则观众只会看到失败。

然后打开 **Settings → Semantic Compilation**：

1. 页面应承认已经有数据源，而不是 “Please connect any data source”。
2. **Distinct Value Scanning** 可以保持打开。它从下一次编译起生效，让低基数列的取值更完整。
3. 打开 **Enable Semantic Compilation**。界面会提示已经触发一次编译；之后大约每 24 小时再跑一次。
4. 停在状态上，直到变成 **Semantic compilation is ready**，并出现 Last semantic compilation 时间。
5. 失败就读 ingestion 日志，修钥匙或连接后再试。不要为了“清掉失败”去点 Reset。

**Reset Semantic Layer** 会删掉每个数据库的语义层再重建。这节课不点它。

编译成功的验收不在这个页面，而在下一幕：Term 不再是 0。45 张表的编译会调用模型，时间以分钟计，录视频时留出等待，或者事先跑完、课堂上只回放状态从空到 ready 的结果。

### 第 6 幕：读术语和关系

证明：编译把物理表收成业务概念，并且能沿着玩家走到别的域。

打开 **Terms**。期望能找到与这些表对应的概念（名字以当次编译为准，不要背死英文复数）：

| 业务概念 | 主要来自 |
|---|---|
| 玩家 | `identity.players` |
| 游戏账号 | `identity.player_accounts` |
| 角色 / 游戏 / 区服 | `game.characters`、`games`、`game_servers` |
| 商城订单 / 商品 | `mall.mall_orders`、`products` |
| 充值订单 / 支付 / 钱包 | `payment` 里对应三张表 |
| 工单 / 坐席 | `support.tickets`、`agents` |
| 活动 / 推广渠道 | `marketing.campaigns`、`marketing_channels` |

打开 **Exploration**，从玩家走到角色、充值订单和工单。要指给观众的关系是：

- 一个玩家对多个角色、会话、商城订单、充值订单、工单
- 充值订单对多笔支付流水；钱包对多笔账本
- 商城订单对多条明细
- 活动与渠道是多对多（`campaign_channels`）
- 玩家与标签是多对多（`player_tag_relations`）

如果编译把「玩家 / 用户 / 账号持有人」收成三个实体，或者把充值金额和商城 GMV 收成同一个属性，记下来，留到第 7 幕用提问暴露。这节课仍然不手工改术语；修正只作为观察，不作为示范步骤。

### 第 7 幕：提问，并对照金标准

证明：Chat 生成的 SQL 用对了表、过滤和单位。执行成功本身不算对。

打开 **Chat**，输入框是 “Ask a Question…”。一次只问一题，等这一题结束再发下一题。下面五题覆盖活跃、商城、充值、归因和跨域。金标准来自 `sql/analytics-workload.sql`，种子与锚定日固定，所以数字应当能对上。

| 题 | 在界面里这样问 | 对的时候应看到 |
|---|---|---|
| Q01 | 锚定日的 DAU 是多少？按当日有登录会话的玩家去重。 | **205**。SQL 用 `game.player_sessions`，按 `login_at` 的日期去重 `player_id` |
| Q08 | 商城钻石 GMV 和人民币 GMV 分别是多少？用商城订单实付，两种币不要加总。 | CNY **272294.00**，DIAMOND **7426620.00**。条件落在 `mall.mall_orders.paid_amount` 和 `price_currency` |
| Q13 | 充值成功总金额是多少人民币？用充值订单标价，只要成功订单。 | **869068.00**。用 `recharge_orders.order_amount` 且成功，不要改用 `payment_transactions.paid_amount` |
| Q30 | 哪个 first_touch 渠道带来的充值成功金额最高？ | 归因类型必须是 `first_touch`，再连到成功充值。不要把三种归因加在一起 |
| Q32 | 高价值玩家的工单主要是哪些类型？ | 从 `player_type = whale`（或等价的高价值标签）走到 `support.tickets` 的类别。不要把全体玩家的工单当成答案 |

讲每一题时都打开生成的 SQL，按这个顺序看：

1. 人口：是全体玩家、当日活跃，还是 whale。
2. 度量：是 `order_amount`、`paid_amount` 还是 `cost_amount`。
3. 单位：CNY 和 DIAMOND 有没有被加在一起。
4. 连接：是否经过 `player_id`，有没有把广告花费和归因做成笛卡尔积。
5. 行是否被截断。Chat 展示有上限，截断了就不能把画面上的行说成全量。

对不上就停，把生成 SQL 和 `sql/analytics-workload.sql` 里同一题并排。不要换一种说法反复追问，直到模型碰巧说出金标准数字。

其余 30 题留在 `analysis-questions.md`，不在这一课里逐题点。

## 7. 这一课不要做的事

1. 不要改 Auto-Ontology 源码、根目录 `docker-compose.yml` 或目录库里的行来「修」一个答案。
2. 不要用 `starsea` 写账号做连接。
3. 不要在编译前手工创建 Term 或 SQL Attribute，那会让观众以为本体是预先写好的。
4. 不要点 Semantic Compilation 的 Reset。
5. 不要把 3001 端口上的另一套服务当成 Auto-Ontology。
6. 不要把聊天记录说成已经发布的指标。本课不导出模型，也不把结果写回业务库。

## 8. 视频分镜（审核用）

审这张表即可。通过之后再按幕录，不在文档未定时开录。

| 镜号 | 画面 | 时长感 | 说的那一句 |
|---|---|---|---|
| 1 | 业务链路和六域表 | 短 | 星海是一套手游经营数据，六个域靠玩家连起来 |
| 2 | 金额五口径 | 短 | 充值、实收、商城、钱包、广告花费不能混 |
| 3 | 两个端口：3000 和 5433 | 短 | 本体在 3000，业务库在 5433 |
| 4 | 登录后的 Chat 空页 | 短 | 从问题页进来，但先证明数据接上了 |
| 5 | Connections 里的 `starsea_gaming` | 短 | 只用只读账号，库名就是业务库 |
| 6 | Data 里展开六个 Schema | 中 | 45 张表已经在目录里，术语还没有 |
| 7 | 点开玩家、充值订单、商城订单 | 中 | 外键和金额列是编译前仅有的结构语义 |
| 8 | Semantic Compilation 开关与 ready | 中 | 术语由编译产生；Reset 不在这节课里 |
| 9 | Terms 里的玩家和订单 | 中 | 业务名词落到了表上 |
| 10 | Exploration 上从玩家走到工单 | 中 | 跨域走的是同一玩家 |
| 11 | Chat：DAU = 205 | 中 | SQL 必须按当日会话去重 |
| 12 | Chat：两种商城 GMV | 中 | 两种币分开 |
| 13 | Chat：充值 869068 | 中 | 这是订单标价，不是渠道实收 |
| 14 | Chat：first_touch 渠道、whale 工单 | 中 | 归因类型和玩家分层要写进 SQL |
| 15 | 金标准 SQL 并排 | 短 | 数字一致还要路径一致；对不上就记缺口 |

第 8 镜如果当场编译太久，可以剪入「开关打开」和「已经 ready」两段，中间用一句话说明编译在后台进行。不要剪掉失败却配上成功的口播。

## 9. 讲完怎样算过关

- [x] 观众能指出 5432 是目录库、5433 是星海库
- [x] Connections 里是 `starsea_readonly` @ `127.0.0.1:5433` / `starsea_gaming`
- [x] Data 里六个 Schema 合计 45 张表
- [x] 编译历史从「从未跑过」变成一次成功；Terms 不再是 0
- [x] 五道示范题的 SQL 用对了表、过滤和单位；数字与上表一致，或明确记下偏差
- [x] 没有手工预置术语，没有点 Reset，没有把口令读出来

前三项在菜单讲解视频里核对过。后三项的实测写在下一节。数字对上的题，仍要看 SQL 用的是哪一列。

## 10. 课堂记录（2026-11-23）

菜单讲解视频：`docs/tutorial-assets/auto-ontology-menus.mp4`。
编译之后的提问视频：`docs/tutorial-assets/auto-ontology-after-compile.mp4`。

这一节只记当天界面上实际出现的结果。金标准仍以 `sql/analytics-workload.sql` 为准。

### 编译

14:01 打开 Semantic Compilation。第一次编译 14:01:52 开始，14:30:43 记为成功。过程中有 7 张表的结构化输出被模型接口拒绝（请求里的 `guided_json` 字段返回 400），这 7 张表当时没有术语：`identity.player_tags`、`mall.mall_orders`、`mall.mall_refunds`、`mall.product_categories`、`mall.product_items`、`marketing.campaign_channels`、`marketing.campaign_rewards`。其余表已经写出术语。

14:31 再触发一次编译。这一次只补还没有术语的表，没有点 Reset。14:36:53 再次成功。界面显示 **Semantic compilation is ready**，Last semantic compilation 为 Nov 23 2026, 14:36 +08:00。Distinct Value Scanning 保持打开。

结束后：45 个 Term，45 个 Concept，75 条 semantic FK，0 个 term family，0 个 SQL Attribute。Players 的说明是 “Business entity represented by table players”，关联术语里能看到 Mall Orders、Recharge Orders、Tickets、Player Character、Player Session、Wallets。Battle 的说明更具体。很多列属性的描述仍是空的。Exploration 的语义图以 Players 为中心，连到角色、商城订单、充值订单、工单和活动。

### 五道题

每题单独开一个对话，问法与第 7 幕相同，不再换说法追问。DAU 这一题的前两次请求在写出 SQL 之前就中断了，界面是 “I couldn't write a query…”，没有 SQL，也没有数字。同一句问法在模型请求能够完成之后，得到下面的结果。

| 题 | 界面上的数字 | SQL 实际用了什么 | 和金标准 |
|---|---|---|---|
| Q01 | **205** | `game.player_sessions`，取 `login_at` 最大的那天，`count(distinct player_id)` | 数字和路径一致。金标准写的是 `login_at::date`，生成 SQL 用 `date_trunc('day', login_at)` |
| Q08 | CNY **272294**，DIAMOND **7426620** | `mall.mall_orders.paid_amount`，按 `price_currency` 分组，两种币没有加总 | 数字一致。SQL 没有写 `status IN ('paid','delivered','refunded','partial_refunded')`。当天库里取消订单的 `paid_amount` 是 0，所以合计没有被拉高 |
| Q13 | **869068** | 成功的 `recharge_orders` 连到 `recharge_products`，对 `price_amount_cny` 求和 | 数字一致。金标准求和的是 `recharge_orders.order_amount`。这份种子里两列在成功订单上的合计都是 869068.00，所以不能把这次路径说成已经用了订单标价列。它也没有改用 `payment_transactions.paid_amount` |
| Q30 | 信息流广告 **212344** | `attribution_type = 'first_touch'`，`recharge_orders.status = 'success'`，`sum(order_amount)`，只返回第一名 | 最高渠道和金额与金标准第一名一致。SQL 多经过了 `identity.players`，并且 `LIMIT 1`，画面上没有其余渠道 |
| Q32 | 充值未到账 55，退款申请 23，商城商品问题 18，游戏玩法咨询 18，账号异常 17，游戏 BUG 16，活动奖励问题 13，违规处罚申诉 12 | `identity.players.player_type = 'whale'`，连到 `support.tickets` 和 `ticket_categories` | 八类计数与金标准一致。结果写明 1–8 out of 8，没有截断。正文只点了前五类，表里有全部八类 |

这五题都留在 Chat 里，没有存进 Analysis，也没有导出模型。
