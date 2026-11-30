# 现有环境与语义资产盘点

盘点时间：2026-11-25 22:11（UTC+8），对应 UTC `2026-11-25T14:11:43Z`。

本阶段只读。没有新建或删除连接，没有清空模型，没有触发语义编译重置，没有改 Auto Ontology 源代码，也没有改用户的 MCP 配置。

证据来自三类只读操作：

- 网关 `http://127.0.0.1:3000`。用根目录 `.env` 里的管理员走 `POST /api/auth/sign-in/email`，会话角色为 `admin`。业务数据请求都走这个网关。
- 目录库 `auto_ontology`（本机 `localhost:5432`）的只读 SQL。连接 JSON 里的口令没有写出。
- 两个业务库的只读账号。只做了行数、约束、注释和“是否存在手机号列”这类统计，没有导出明细。

FastAPI `:3101` 只打了不需要登录的健康检查。

## 1. 结论

系统在本机以开发方式运行，版本 1.3.0，界面、后端、采集服务和目录库都健康。两个 PostgreSQL 业务库已经接入并完成目录抽取，语义编译开关是开的，最近一次编译在今天 15:53 成功。

已经生成的语义资产是「一张表一个 Term、一个 Concept」：71 个 Term、71 个 Concept、466 个 Column Attribute、120 条语义外键。表和列的向量都在。没有任何同义词、人工修改、认证、SQL Attribute、指标 SQL、查询历史或跨库关系。

两个库分别是星海互动游戏库和梧桐咖啡门店库。字段名有订单、支付、退款这类表面重合，但没有共同主键，也没有跨库外键。咖啡会员表的源库注释写明，有一段手机号预留给将来和星海玩家对齐；星海库里目前没有手机号或邮箱列。这条对齐现在做不成。

## 2. 部署与版本

| 项 | 实际值 |
| --- | --- |
| 代码版本 | `pyproject.toml` 与 `frontend/package.json` 都是 `1.3.0` |
| Git | `70a7a555`，2026-11-22，`Add StarSea Gaming Stage 6 ontology validation materials` |
| 部署方式 | 开发进程，不是 Helm，也不是根目录 `docker compose` 整栈 |
| 界面 | `next dev -p 3000`，Next.js 16.3.8。2026-11-23 15:10 启动，盘点时仍在 |
| 后端 | `uvicorn auto_ontology.server.__main__:create_app --factory --host 127.0.0.1 --port 3101` |
| 采集 | `python -m auto_ontology.ingestion_service`，监听 `3102` |
| 目录库 | 容器 `postgres`，镜像 `pgvector/pgvector:pg17`，`0.0.0.0:5432` |
| Schema 版本 | Alembic `0b6f3c2a9d14`。`/api/health` 报告迁移状态 `ok` |
| 扩展 | `vector` 0.8.7，`pg_trgm` 1.6 |

本机 `3001` 和 `3002` 被另一套 Dify 容器占用，所以 Auto Ontology 后端和采集改到了 `3101`、`3102`。根目录 `.env` 与此一致：`PYTHON_API_URL=http://127.0.0.1:3101`，`INGESTION_SERVICE_URL=http://127.0.0.1:3102`，`APP_URL=http://localhost:3000`。浏览器应只开 `http://localhost:3000`。

`CONNECTION_STRINGS` 没有配置。`GET /api/connections/source` 返回 `false`，抽取走的是界面里保存的连接，不是环境变量里的连接串。

## 3. 服务健康

| 检查 | 结果 |
| --- | --- |
| `GET http://127.0.0.1:3000/api/health` | 200，`status=ok`，目录库 Postgres `ok` |
| `GET http://127.0.0.1:3101/api/health` | 200，Postgres `ok`，迁移 `0b6f3c2a9d14` |
| `GET http://127.0.0.1:3101/api/health/live` | 200 |
| `GET http://127.0.0.1:3102/health` | 200，同样的迁移版本 |
| `GET http://127.0.0.1:3102/health/live` | 200 |
| `127.0.0.1:3003` | 连接被拒绝。MCP 进程没有起来 |
| `127.0.0.1:5050` | 未监听。pgAdmin 没开 |

业务库容器：

| 容器 | 镜像 | 端口 | 状态 |
| --- | --- | --- | --- |
| `starsea-gaming-postgres` | `postgres:17` | `5433` | healthy，已运行约 2 天 |
| `wutong-coffee-postgres` | `postgres:17` | `5434` | healthy，已运行约 31 小时 |

## 4. 模型与功能开关

模型都指向 NVIDIA 的托管接口。四个 API Key 都已填写，且不是 `.env.example` 里的 `nvapi-your-api-key-here`。本报告不记录 Key。

| 角色 | 端点主机 | 模型 |
| --- | --- | --- |
| 默认 / 推理 / 非推理 | `integrate.api.nvidia.com` | `nvidia/nemotron-3.5-lightning-30b-a3b` |
| Embedding | `integrate.api.nvidia.com` | `nvidia/nemotron-3.5-embed-1b` |
| Rerank | `ai.api.nvidia.com` | `nvidia/nemotron-3.5-rerank-8b` |

因此目录描述、列样本和后续 Chat 都会把相应文本发到 NVIDIA 的模型服务。这是当前部署的数据边界，不是本地模型。

功能开关以网关返回为准，并与 `frontend.configurations` 对照：

| 开关 | 已配置 | 生效值 | 依据 |
| --- | --- | --- | --- |
| Semantic Compilation | 是，值为 `true` | 开 | `GET /api/configurations/semantic-compilation` |
| Distinct Value Probing | 是，值为 `true` | 开 | 同上路径的 distinct-value-probing |
| PII Detection | 库里没有这一行 | 关 | 网关 `enabled: false`。该开关缺省为关 |
| Visualization | 库里没有这一行 | 开 | 网关 `enabled: true`。缺省为开 |
| SQL 超时 | 库里没有这一行 | 30 秒 | 网关 `seconds: 30` |
| KumoRFM | `KUMO_RFM_API_URL` / `KUMO_RFM_API_KEY` 都不存在 | 未配置 | 不向外部预测服务上传数据 |
| 语义外键禁止查库 | `PREVENT_SEMANTIC_FK_DB_QUERIES` 不存在 | 允许查库 | 推断关系可以对照源库取值 |

编译状态 `GET /api/semantic-compilation/status`：

- `calculated: true`
- `running: false`
- `last_success_at: 2026-11-25T07:53:21Z`（当天 15:53，UTC+8）
- `last_failure_at: null`

`semantic_compilation_history` 有 6 次运行，全部 `succeeded`，没有失败行，也没有未结束行。最近一次耗时约 215 秒。更早几次在 11 月 23 日和 24 日，最长约 32 分钟。目录抽取时间：星海 `pulled = 2026-11-25T07:10:35Z`，梧桐 `pulled = 2026-11-25T07:10:40Z`。

## 5. 身份、API 与 MCP

| 项 | 结果 |
| --- | --- |
| 账号 | `frontend."user"` 只有 1 个，角色 `admin`，邮箱已验证 |
| SSO | `ssoProvider` 0 行。登录是本地邮箱口令 |
| API Token | `frontend.apikey` 0 行。还不能用 Token 调网关 |
| OAuth Client | `oauthClient` 0 行。没有 MCP 客户端注册过 |
| 会话 | 本次盘点用管理员会话调通了网关 |
| 已有对话 | 8 个 conversation，26 条 message。说明 Chat 以前被用过，本阶段没有新提问 |
| MCP | `AUTO_ONTOLOGY_MCP_PUBLIC_URL=http://localhost:3003`，端口没进程。用户目录下没有 `~/.cursor/mcp.json`。本阶段没有改全局 MCP 配置 |
| Zone | 1 个测试 Zone，名称 `test-zones`，描述「这是一个测试 zone」。目标是星海的 `game`、`identity` 两个 schema |
| Rule / Tag | 都是 0 |

管理员口令能登录，并且命中了仓库 `.env.example` 示例口令的特征片段。口令本身不写入本报告。这是本地实例的风险，后面的安全评估会单独写。

`GET /api/datasources/dbs` 返回 `count: 2`。`GET /api/terms?limit=2` 返回 `total: 71`。`GET /api/sql-attributes` 返回 HTTP 405；目录表 `sql_attribute` 行数是 0，所以「没有 SQL Attribute」以目录为准。`GET /api/exploration/graph` 返回 71 个节点、120 条边，节点带表名、库名和列数，边带 `via_foreign_key`。这是表级图，不是另一套跨库图谱。

## 6. 数据源

两条连接都是 PostgreSQL，存在目录节点的 `connection` JSON 里（没有走 Vault）。口令非空。下面只保留连接身份。

| 目录名 | 主机 | 端口 | 库名 | 用户 | 方言字段 |
| --- | --- | --- | --- | --- | --- |
| `starsea_gaming` | `127.0.0.1` | 5433 | `starsea_gaming` | `starsea_readonly` | 空 |
| `wutong_coffee` | `127.0.0.1` | 5434 | `wutong_coffee` | `wutong_readonly` | 空 |

库级 description 都是空的，也都没有认证。

### 6.1 星海互动 `starsea_gaming`

业务是两款手游（目录里 `game.games` 正好 2 行）的玩家、角色、对局、商城、充值、钱包、工单和投放。数据窗口没有在本阶段逐列重算，行数是盘点当时的精确 `count(*)`。

6 个 schema，45 张基表，0 视图，0 物化视图，406 列。源库 45 个主键、84 条外键、28 个唯一约束。每张表都有中文表注释。没有 `pg_stat_statements`。没有名为 phone、mobile 或 email 的列。

| Schema | 表 | 列 | 精确行数 | 外键 | 主键 |
| --- | ---: | ---: | ---: | ---: | ---: |
| `game` | 11 | 98 | 130,712 | 19 | 11 |
| `identity` | 6 | 47 | 6,775 | 6 | 6 |
| `mall` | 7 | 66 | 44,839 | 16 | 7 |
| `marketing` | 7 | 64 | 18,247 | 15 | 7 |
| `payment` | 7 | 70 | 34,159 | 13 | 7 |
| `support` | 7 | 61 | 21,951 | 15 | 7 |
| 合计 | 45 | 406 | 256,683 | 84 | 45 |

行数集中在事件和流水，不是维表：`game.game_events` 50,000，`game.player_sessions` 30,000，`payment.wallet_ledgers` 20,001，`game.battle_participants` 20,104，`mall.item_delivery_records` 19,690。玩家 `identity.players` 2,000，角色 `game.characters` 3,000，商城订单 9,537，充值订单 6,000。

主链路由外键串起来，枢纽是 `identity.players.player_id`。玩家、账号（`player_accounts`）、角色不是同一张表。充值订单、支付流水、商城订单、钱包流水是四套金额，列名里都可能出现 amount，不能当成同一个指标。

### 6.2 梧桐咖啡 `wutong_coffee`

业务是连锁咖啡：门店、班次、会员、饮品配方、进销存、堂食/外卖订单和储值。6 个 schema，26 张基表，0 视图，180 列。源库 26 个主键、37 条外键。每张表都有中文表注释。没有 `pg_stat_statements`。

| Schema | 表 | 列 | 精确行数 | 外键 | 主键 |
| --- | ---: | ---: | ---: | ---: | ---: |
| `catalog` | 4 | 23 | 96 | 3 | 4 |
| `channel` | 3 | 18 | 288 | 3 | 3 |
| `member` | 6 | 46 | 5,095 | 10 | 6 |
| `org` | 5 | 32 | 8,813 | 5 | 5 |
| `supply` | 4 | 26 | 1,656 | 7 | 4 |
| `trade` | 4 | 35 | 11,590 | 9 | 4 |
| 合计 | 26 | 180 | 27,538 | 37 | 26 |

`org.brands` 1 行，`org.stores` 12 行，`org.cities` 4 行，`member.members` 600 行，`trade.orders` 2,880 行，`trade.order_items` 5,762 行。`org.shifts` 有 8,760 行，是班次排班，不是订单。会员手机号 600 个互不相同；其中 80 个落在源库注释预留的号段里。本报告不列出号码。

金额至少分三套：订单 `paid_amount`、支付 `paid_amount`、退款 `refund_amount`。储值余额和积分流水不是人民币收入。配方 `quantity` 是原料用量，和订单明细数量不是一回事。

## 7. 目录采集结果

目录里的表数、列数、主键数、外键数与两个源库一致：71 表、586 列、71 个主键、121 条物理外键。`table_type` 全部是 `base table`。视图没有被漏掉，因为源库里也没有视图。

| 采集项 | 结果 |
| --- | --- |
| 物理外键 | 121 条，全部落在同一个库内。跨库外键 0 |
| 表描述 | 71 张表的目录 description 全空。源库表注释没有抄进来。例如星海 `game.missions` 的注释是「游戏任务定义」，目录里仍是空 |
| 列描述 | 466 / 586 列有描述。抽查的 6 列都和源库中文注释不一致，是英文生成句 |
| 列样本 | 星海 151 列、梧桐 75 列有 `sample_values` |
| 去重取值 | 星海 169 列、梧桐 63 列有 `distinct_values` |
| 唯一性标记 | 星海 188 列、梧桐 58 列 `is_unique=true`（按 schema 计数相加） |
| 格式推断 | 只有 5 列写了 `format` |
| PII | `pii_processed` 全部为 false，Tag 为 0。与 PII 开关关闭一致 |
| 查询历史 | `sql_query` 0 行。两个源库都没有 `pg_stat_statements`。观察到的 JOIN / UNION 也是 0 |
| 表、列向量 | `vdb.data_objects_layer` 657 行，等于 71 张表 + 586 列，embedding 无空值 |
| 语义向量 | `vdb.semantic_layer` 537 行：71 个 Term + 466 个 Column Attribute |

列描述的生成痕迹很明显。星海 `identity.players.player_type` 的源注释是「付费分层：free/light_payer/mid_payer/whale」，目录描述变成 “Classifies players by spending tier or access level, inferred from samples free, light_payer, mid_payer, and whale.” 样本被写进了描述，中文业务注释没有保留。

未挂 Column Attribute 的 120 列，名字几乎全是 `*_id`（`player_id` 15 次、`game_id` 13 次、`character_id` 9 次、`store_id` 7 次等）。这和「引用列走语义外键、不做成该表自己的属性」一致。例外是 `payment.wallet_ledgers.campaign_reward_id`：它在源库和目录里都是外键，指向 `marketing.campaign_rewards`，但被做成了 Column Attribute，没有语义外键。物理外键 121 与语义外键 120 的差额就是这一条。

## 8. 语义模型

编译产物是按库隔离的。Term 通过 Concept 归属数据库：星海 45，梧桐 26。每张表恰好挂一个 Term。没有未映射的表，也没有一个 Term 挂多张表。

| 资产 | 数量 | 认证 | 人工修改 |
| --- | ---: | ---: | ---: |
| Term | 71 | 名称 0，描述 0。接口上的 `certification` 为 `pending` | 0 |
| 有描述的 Term | 57 | — | — |
| 有同义词的 Term | 0。接口返回空数组 | — | — |
| Concept | 71 | 0 | 0 |
| Concept Key | 68 | — | — |
| Column Attribute | 466 | 0 | 0 |
| 列到属性的链接 | 466 | — | — |
| SQL Attribute | 0 | 0 | 0 |
| 语义外键 | 120，全部 `use_in_join_paths=true` | — | — |
| 其中没有物理外键支撑的 | 0 | — | — |
| Term Family | 0 | — | — |
| 自定义分析 / PQL | 0 / 0 | — | — |

Concept 与 Term 一一对应，还没有出现「多张表合成一个业务实体」。68 个 Concept Key 对 71 个 Concept，有 3 个 Concept 没有键。本阶段没有逐个点名，留到质量评估时核对。

描述风格偏模板。例如 Ad Cost 是 “Represents a single advertising cost record.”，Battle 是 “Core entity representing a battle record...”。14 个 Term 完全没有描述：

- 星海：Campaign Channel、Character Attribute、Game Event、Game Server、Player Account、Product Item、Wallet
- 梧桐：Brand、City、Order、Order Item、Payment、Shift、Stored Value Ledger

这里已经能看到命名问题，后面会重点查，本阶段只记录原状：

- 星海同时有 `Player Account` 和 `Player Account (starsea_gaming.identity.players)`。后者才挂着 10 个属性，对应 `identity.players`。裸名 `Player Account` 没有描述。玩家和账号被收成了两个容易混淆的 Term。
- 梧桐的 `Order`、`Payment`、`Refund` 与星海的 `Mall Order`、`Payment Transaction`、`Mall Refund` 不是同一个 Concept。Concept 的唯一约束是「库 + 名称」，系统没有把两边收成统一实体。
- 编译标成 junction 的表有 10 张：星海 `battle_participants`、`player_tag_relations`、`campaign_channels`、`campaign_participations`、`player_attributions`、`ticket_assignments`；梧桐 `platform_stores`、`purchase_order_items`、`stock_wastes`、`store_inventories`。后四张里至少采购明细、报损、库存更像业务事实表，不像单纯桥表。标记还没有人工改过。

没有 Metric，也没有 SQL Attribute，所以「充值成功金额」「商城 GMV」「储值余额」这些口径目前都不在语义层里。列属性最多的 Term 是 Mall Order（11）、玩家那条带库名前缀的 Player Account（10）、Marketing Campaign（10）、Recharge Order（10）、梧桐 Order（10）。最少的是 Store Inventory、Campaign Channel、Recipe，各 3 个。

Lineage 方面，目录有列到属性、表到 Term、Term 到 Concept、语义外键到 Concept Key。没有查询历史血缘，也没有指标表达式血缘。认证历史为空，因为没有任何 certified 标志。

## 9. 两个库之间的潜在关联

目录和图都没有跨库边。相同表名 0 个。两边都出现的列名有 19 个，业务上值得看的是：

| 列名 | 出现位置 | 能不能当成同一实体 |
| --- | --- | --- |
| `order_no` | 星海商城订单、星海充值订单、梧桐销售订单 | 同名不同业务。充值单和商城单在星海内部已经不是同一张单 |
| `paid_amount` / `paid_at` | 星海商城订单、星海支付流水、梧桐订单、梧桐支付 | 同名，统计口径不同 |
| `refund_amount` / `refunded_at` / `reason_code` | 星海商城退款、星海支付退款、梧桐退款，外加梧桐积分流水的 `reason_code` | 退款不是同一个事件；`reason_code` 在积分账里含义更宽 |
| `account_id` | 星海 `player_accounts`，梧桐储值账户和储值流水 | 名字相同，不是同一个账号体系 |
| `balance` | 星海钱包，梧桐储值账户 | 一个是游戏钱包，一个是门店储值 |
| `nickname` | `identity.players`，`member.members` | 展示名，不是键 |
| `ledger_id` / `entry_type` / `occurred_at` | 星海钱包流水，梧桐储值或积分流水 | 账本结构相似，不是同一本账 |
| `status` / `created_at` / `quantity` | 大量表 | 通用字段 |

源库注释给出了唯一一条明确的跨库意图：`member.members.mobile_phone` 写着一段 E.164 号段预留给将来和星海玩家对齐，并写明星海玩家表还没有这一列。目录生成的英文描述只说这是带 `+86` 的手机号，把这句对齐说明丢掉了。实测星海没有任何手机号或邮箱列，所以即使用这 80 个预留会员，也无从 JOIN。

现阶段的跨库结论：

- 原生跨库 JOIN：不支持。两条连接是两个 Postgres 实例，Auto Ontology 的外键和语义外键都限定在单个 `catalog_database` 内。
- 语义映射：现在没有共享 Concept，也没有跨库 Relationship。
- 数据库侧：没有 FDW，也没有统一业务键。
- 若要打通：需要先有稳定的统一标识（注释里准备的是手机号，星海侧尚未落地），再决定是进一个分析库，还是在语义层手工建立映射。不能把两次独立查询的结果叫成跨库 JOIN。

## 10. 本阶段明确没做的事

- 没有打开 Web UI 逐页点击。网关返回的库、Term 总数、编译状态和开关已经核对；界面点击留到本体管理和 Chat 阶段。
- 没有调用 MCP。服务没启动，也没有 OAuth 客户端。不改 `~/.cursor/mcp.json`。
- 没有重新抽取、没有重新编译、没有 `POST /api/semantic-compilation/reset`。
- 没有导出或导入模型。
- 没有为了体验去补同义词、认证或指标。那些是后面的小范围修改，做之前会先记下原值。
- KumoRFM 未配置。不会把业务数据上传到预测服务。

## 11. 对下一阶段的约束

自动本体生成已经跑完一轮，产物就是上面这 71 个 Term。下一阶段只核对这次编译已经留下的目录、描述、外键、样本和向量，不重置编译。

若要补指标或改一个有歧义的 Term，只改那一条，并先把改前文本记下来。`Player Account` 这条重名，以及 14 个空描述，是最先该看的质量问题。跨库问题在统一标识出现之前，不构造伪 JOIN。
