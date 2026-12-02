# 完整体验记录

记录时间起点：2026-12-01。实例是本机开发进程，版本 1.3.0。结果只使用 pass、fail、unsupported、not-enabled。本文不记录口令、密钥、令牌或直接标识样例。

调用都走网页网关 `http://localhost:3000`。后端 `127.0.0.1:3101` 只打了不需要登录的健康检查，没有伪造用户身份。

## 基线

| 项 | 值 |
| --- | --- |
| 界面 | `localhost:3000` |
| 后端 | `127.0.0.1:3101` |
| 采集 | `127.0.0.1:3102` |
| 版本 | 1.3.0（采集启动日志与 `frontend/package.json`） |
| 迁移 | `0b6f3c2a9d14` |
| 导入前星海术语数 | 45 |
| 导入前梧桐术语数 | 26 |
| 术语合计 | 71 |

## 台账

| 功能点 | 入口 | 结果 | 观察 |
| --- | --- | --- | --- |
| 网页健康检查 | `GET /api/health` | pass | `status=ok`，目录库 ok |
| 后端健康检查 | `GET :3101/api/health` | pass | `status=ok`，迁移 ok |
| 后端存活检查 | `GET :3101/api/health/live` | pass | `status=ok` |
| 采集健康检查 | `GET :3102/health` | pass | `status=ok`，迁移 ok |
| 采集存活检查 | `GET :3102/health/live` | pass | `status=ok` |
| 邮箱口令登录 | `/login` | pass | 只有 Email、Password、Sign in |
| 关闭自助注册 | `/login` | pass | 页面正文是 Email、Password、Sign in，没有 Sign up。代码 `disableSignUp: true` |
| 退出后再登录 | 用户菜单 Sign out | pass | 退出回到 `/login`，再次登录进入 `/chat` |
| pgAdmin | `localhost:5050` | not-enabled | 端口没有监听 |
| 语义层未就绪空态 | `/chat` | pass | 已编译，页面是提问框，没有 “Semantic Layer Not Ready”。没有用重置去制造空态 |
| 目录树到列 | `/data` | pass | 星海 `identity.players.player_id`，梧桐 `member.members.member_id`。`player_id` 被其他表的外键引用 |
| 列样本 | `/data` 的 `players.nickname` | pass | 样本区有 5 条，正文未抄进本记录 |
| 去重取值 | 目录列 `campaigns.campaign_code` | unsupported | 目录里 232 列有去重取值。Data 列页面不展示这个字段 |
| 格式推断 | 目录列 `org.employees.hired_on` | unsupported | 目录里 5 列有 format。Data 列页面不展示 |
| 唯一标记 | 目录列 `campaigns.campaign_code` | unsupported | 目录里 246 列 `is_unique`。Data 列页面不展示 |
| 表类型 | `GET /api/exploration/graph` | pass | 71 张都是 base table。视图留到第三库 |
| 查询历史 | 表详情 | pass | 只有 `payment.recharge_orders` 有 1 条已存 SQL。有意的查询历史来源留到第三库，不手工插入 |
| 改库、schema、表、列描述 | `PATCH /api/nodes/{id}` | pass | 四处写入后回读一致，并改回原描述。库和 schema 原来是空描述，回写为空字符串 |
| 连接列表与测试 | `/settings/connections` | pass | 两条 PostgreSQL 都在。测试 `replacing` 后 success。星海设了 schema 范围，两条都没有表名正则 |
| 界面引擎列表 | 新建连接向导 | pass | Kyuubi、ClickHouse、Databricks、HeavyDB、MySQL、PostgreSQL、Snowflake、Trino。向导已取消，没有新建连接 |
| DuckDB 与 SQLite | 向导与环境变量 | not-enabled | 向导没有这两项，本环境也没有对应实例 |
| 连接来源开关 | `GET /api/connections/source` | pass | `false`，走的是界面连接 |
| Vault | 环境变量 | not-enabled | 没有 Vault 配置 |
| 术语搜索、详情、描述与改名 | `/terms` | pass | 搜索 City，打开 `?focus=` 详情。描述写入后回读一致。改名为 City Area 后回读一致，再改回 City。术语向量文本随名称和描述更新 |
| 术语认证 | `PATCH /api/terms/{id}` | pass | 只认证描述时汇总是 partial。名称也认证后仍是 partial，因为列属性还是待审。5 个列属性全部认证后汇总变为 certified。观察后认证标志已改回 pending，描述保留 |
| 列属性编辑与向量文本 | 术语 City 的 City Code | pass | 名称、描述、认证、样本都能写入并回读。只改描述或认证时向量文本不变。改名称或样本后向量文本变化，并已改回。样本 4 条，正文未抄进本记录 |
| 只保存同义词 | `PATCH /api/terms/{id}` | unsupported | 只提交同义词返回 422，`No Term fields to update`。详情里同义词是破折号，编辑表单没有同义词输入 |
| 表图与语义图 | `/exploration` | pass | 语义图 71 个节点、163 条边。表图 71 个节点、120 条边。筛选梧桐后语义图 Terms 26。缩放从 100% 到 375% 再重置。指针落在 City 上，节点高亮并打开详情 |
| 库内路径与跨库路径 | 探索详情 | pass | City 到 Store 有 4 跳：PROPERTY_OF、SEMANTIC_FK、CONTAINS、REPRESENTS。Player Account 到 Member Account 是 0 跳。表 `recharge_orders` 有 1 条已存查询和 4 个术语。列 `city_code` 有列属性、没有外键。列属性 City Code 挂 1 列。SQL 属性 Successful Recharge Order Amount 能打开。已存查询挂 2 列、1 表、1 个 SQL 属性。City 的语义相关节点 2 个，充值表的数据相关节点 8 个 |
| 改语义边 | `POST/PATCH /api/exploration/edges` | unsupported | 已有边集合只读，POST、PATCH、PUT 都是 405。`/api/semantic-fks` 与 `/api/exploration/semantic-edges` 是 404。界面没有改边控件。`wallet_ledgers.campaign_reward_id` 这条缺边没有写入入口 |
| Discovery 搜索 | `/discovery` | pass | 查询 city。描述开：All 18 = Terms 1 + Column Attributes 8 + Columns 9。只留 Terms：All 1 = Terms 1。关掉描述：All 8 = 1 + 3 + 4。标签只有 (Blanks)，页面写着还没有标签，未标记与全量相同。库筛到梧桐且描述关：All 4 = Columns 4，术语被库筛选掉。同义词没有单独开关，City 没有同义词，打开或关闭同义词计数不变。分栏合计等于 All |
| 指标校验与编辑 | `POST /api/sql-attributes` | pass | 完整 `SELECT COUNT(*)` 校验 valid。创建后只改描述，表达式不变。整条替换后表达式换成带 `status = 'success'` 的计数。认证后表达式仍是替换后的那条。描述建议返回 `data` 为 null。临时指标已在下一步删除 |
| 删除临时指标 | `DELETE /api/sql-attributes/{id}` | pass | 临时指标删除后 404。原有 Successful Recharge Order Amount 仍在，充值术语下只剩这一条 |
| SQL 分析 | `/analysis?focus=` | fail | 合法 `SELECT COUNT(*)` 校验通过，创建、改描述、同名 409、深链打开和删除都成功。未知表 `payment.not_a_table` 的校验返回 500，正文只有 Internal Server Error，没有 422 |
| PQL 分析 | `/analysis?focus=&mode=pql` | pass | 创建后深链打开，标题是 PQL Analyses，正文是这条 PQL。改描述后删除，列表里不再有这条 |
| 已定义指标与已存分析 | `/chat` | fail | 指标名出现在回答里，正文也写了 `SUM(order_amount)`，但 `sql_code` 为空，没有执行。已存分析 Experience Recharge Count Analysis 的名字和保存的 SQL 出现在正文，同样没有执行。两次 `custom_analyses_used` 都是空数组 |
| 会话增删改与空态 | `/chat?focus=` | pass | 创建后改名为 Experience check renamed，深链打开了这条空会话，消息数 0。页面没有 “Semantic Layer Not Ready”，没有做重置。删除后 404 |
| 单轮与追问 | `POST /api/chat/completions` | pass | 不带 `conversation_id` 的玩家人数题等到 `[DONE]`，事件只有 step、result，没有 charts。同一会话的追问也等到 `[DONE]`，回答已写入会话，这一轮没有执行 SQL |
| 单次流事件 | 玩家人数这一轮 | pass | 见到 step、result、`[DONE]`。sql、charts、error 没有出现 |
| 实体覆盖 | `POST /api/question-entity-coverage` | pass | 同一句玩家人数题的 coverage 是 1.0。问答本身没有调用这个接口 |
| grep 工具 | 环境变量 `TEXT_TO_SQL_REACT_GREP` | not-enabled | 变量没有设置。代码默认关闭 |
| 四类问法 | `/chat` | fail | 玩家人数：未执行 SQL。星海按玩家类型：执行了 `identity.players` 的分组计数，四种类型都在结果里，图表 `content` 长度为 0。梧桐会员：未执行 SQL，回答给出 600。含糊的「订单一共有多少笔」：写不出查询，未执行 SQL |
| 跨库身份 | `/chat` | fail | 没有执行 SQL，所以执行语句没有同时点名两个库，也没有编出 `player_id = member_id`。正文提到了这两个列名，没有 JOIN |
| 编译状态 | `/settings/semantic-compilation` | pass | `calculated` true，`running` false，最近成功 `2026-12-01T10:57:47Z`，没有失败记录。开关开着。页面写的是启动时编译，之后每 24 小时一次。没有点 Reset |
| 模型导出 | `POST /api/model/export` | pass | 全库原生 YAML、梧桐原生 YAML、梧桐 Ossie zip 都写在台账目录之外。全库文件同时含星海和梧桐，没有导入。术语导出有名称和描述，没有 certification，也没有 synonyms。Ossie zip 里是 semantic_model、ontology、mapping |
| 邀请 viewer | `/invite/` 与 `/settings/users` | pass | 邀请页设密码后进入聊天。管理员把显示名改成 Experience Viewer Edited，角色仍是 Viewer。重置密码链接写着 Set a new password，保存后进入聊天。新密码登录成功 |
| viewer 权限 | `/chat`、`/settings`、`/analytics` | pass | 导航没有 Settings 和 Analytics，直接打开这两页都会回到聊天。聊天页可以打开。删除会话返回 403。viewer 为自己签发了 API token，菜单里有 API Tokens |
| 用户组所有权 | `/settings/users` | pass | 组 Experience owners 颜色 `#0ea5e9`，角色 Admin，成员是临时 viewer。把它设为 Shift 的 owner 后，viewer 改描述返回 200，改 City 返回 403。描述已还原为空。删除组后列表回到 No Groups Found，viewer 再改 Shift 返回 403 |
| 临时分区 | `/settings/zones` | pass | 创建 Experience zone，改名为 Experience zone edited，停用再启用。探索标记接口在删除前把 cities 指到这个分区。删除后只剩原有 test-zones，cities 不再带标记 |
| 标签与未标记 | `/discovery` | pass | 查询 cities。只留 Exp tag：All 1 = Tables 1，就是 cities。只留 (Blanks)：All 2 = Terms 1 + Columns 1，cities 被滤掉。未标记搜索写着不能存成规则。从 Exp tag 的命中保存了 Experience hit rule |
| 单点登录 | `/settings/sso` | not-enabled | 页面是空的 OIDC 表单，没有已保存的身份提供方。回调路径是 `http://localhost:3000/api/auth/sso/callback`。登录页只有邮箱和密码。连接上的 SSO 联邦只属于 Databricks，当前没有这种连接 |
| 一次性库 | experience_rooms | pass | 源库里有视图 room_directory、OLD/NEW 的 rooms 和 building、没有外键但取值重叠的 desk 与 badge、桥表 stay_bridge、邮箱和电话列，以及会被拒绝的 secret_rooms。查询历史来自连接器读到的 `pg_stat_activity`，没有手工往目录里插语句 |
| 连接过滤 | `/settings/connections` | pass | 测试成功。创建时带了 schema `kept`、允许正则和拒绝正则。更新后拒绝正则是 `secret\|unused`，两次摄入都是 14 张里留下 13 张，secret_rooms 不在目录里。PostgreSQL 连接器没有按 schema 过滤，skipped.desk_copy 也被摄入。星海和梧桐连接还在。术语总数仍是 71 |
| 查询历史 | `pg_stat_activity` | pass | 连接器读的是 `pg_stat_activity`。desk 和 badge 各有 1 条已存语句，来自当时还开着的 JOIN。没有手工往目录里插语句，所以这一支不是 not-enabled |
| 标签生命周期 | `/settings/tags` | pass | 创建 Experience，改名为 Exp tag，挂到 cities。详情页列出 cities。摘下后目标数是 0，删除后 404 |
| 规则回放 | 摄入 experience_rooms | pass | 创建 Experience rule 后改名为 Experience rule renamed。两次摄入都写着 Re-applied 2 rule(s)，加上 0 个标签，也没有收回。星海没有被这条规则改写。两条临时规则都已删除 |
| 重叠、取消、续看 | `POST /api/chat/completions` | pass | 同一会话重叠请求返回 409，`Conversation in progress`。取消返回 `cancelled: true`。运行中打开 watch 先重放了 step，取消后收到 `[DONE]` |
| 柱状图 | `/chat` | pass | 按玩家类型统计人数。执行了 `identity.players` 的分组计数。图表 `content` 是 `type=bar`，界面画出 free 1400、light_payer 400、mid_payer 160、whale 40。点 CSV 下载了 `玩家类型人数统计.csv`，四行与源库一致 |
| 横向条形图 | `/chat` | fail | 指定星海后执行了按游戏统计商城订单的 SQL。图表事件 `content` 长度为 0，没有 `hbar` |
| 折线图 | `/chat` | pass | 按月统计成功充值金额，执行了 SQL。图表 `type=line`，`content` 长度 1056 |
| 面积图 | `/chat` | pass | 按月累计成功充值金额，执行了 SQL。图表 `type=area`，`content` 长度 1090 |
| 分组柱状图 | `/chat` | pass | 按游戏和玩家类型统计人数，执行了 SQL。图表 `type=grouped-bar`，`content` 长度 648 |
| 差额图 | `/chat` | fail | 指定星海后执行了 SQL。图表事件 `content` 长度为 0，没有 `delta` |
| KPI | `/chat` | pass | 鲸鱼玩家人数执行了 `player_type = 'whale'`。图表是只有 KPI 的块，界面显示 Whale Players Count，值为 40 |
| 折线轮播 | `/chat` | fail | 指定星海后执行了按游戏按月的 SQL。产出的是一张 `type=line`，没有 `chart-carousel`。可视化模型的类型列表里没有轮播 |
| 关闭可视化 | `/settings/agent-settings` | pass | 开关从开到关，回读 `enabled=false`。同一句玩家类型题执行了 SQL，图表 `content` 长度为 0，结果表还在。开关已拨回开，回读 `enabled=true` |
| SQL 超时 | `/settings/agent-settings` | pass | 超时改成 1 秒并保存。`SELECT public.experience_nap()` 被 1 秒语句超时取消，回答写明 exceeded the 1-second statement timeout。已改回 30 秒，回读 `seconds=30`。临时函数已删除 |
| 术语缩写 | `/settings/semantic-input` | pass | 新建 EXPWHALE。提问后执行了 `player_type = 'whale'`，回答是 40。删除后页面不再列出，接口列表为空 |
| 自定义提示 | `/settings/semantic-input` | fail | 提示已保存，要求回答以 EXPERIENCE_PROMPT_OK 开头。随后两题的正文都没有这个标记。清空后删除，页面和接口都不再列出 |
| 编译开关来回 | `/settings/semantic-compilation` | pass | 开关先关，回读 `enabled=false`。采集服务在开关关闭时启动，调度器空闲，三个连接摄入完成。再打开后编译开始。结束后 `running=false`，最近成功 `2026-12-02T03:30:43Z`，没有失败，开关仍是开。下次自动编译写着 `2026-12-03T03:30:43Z`。没有点 Reset |
| 增量编译 | 同上一次编译 | pass | 星海术语仍是 45，梧桐仍是 26。这次一共编译 7 张表，都在一次性库；星海和梧桐是 0 张新表。一次性库编出 12 个术语。概念合并有一次 `guided_json` 的 400，重试后仍失败，但这一轮合并数是 0，整次编译仍写着成功 |
| 视图 | 目录 `kept.room_directory` | pass | `table_type` 是 view。同库其余 12 张是 base table |
| 术语族 | 一次性库编译 | pass | 两个前缀：OLD 含 Room、Old Building，NEW 含 New Rooms、New Building |
| 推断语义外键 | 一次性库编译 | fail | 日志是 4 条已声明外键、0 条进入推断。目录里的 4 条语义边与物理外键相同：`old_rooms.building_id`、`new_rooms.building_id`、`stay_bridge.guest_id`、`stay_bridge.event_id`。`desk.code` 与 `badge.code` 没有声明外键，但编译时已经是列属性，不在未连接候选里 |
| 默认连接 | 一次性库编译 | pass | 上述 4 条 `use_in_join_paths` 都是 true，与日志里的 join default 一致 |
| 未匹配外键列 | 一次性库编译 | fail | 日志写着没有未匹配的疑似外键，附着数是 0。`desk.campaign_reward_id` 已经挂了列属性 `campaignRewardId`，所以没有进入这一步 |
| 查询历史 SQL 属性 | 一次性库编译 | fail | 找到 2 个带 SQL 的术语，新写入的 SQL 属性是 0 |
| 桥表 SQL 属性 | 一次性库编译 | pass | `stay_bridge` 被标成 junction。重排选中 Event Night，写入 SQL 属性 Event Night Guest Bridge，`source=bridgeTable` |
| 默认连接是否保持 | 再编译一次 | pass | 11:46 这次重新写出同样的四条：`stay_bridge.event_id`、`stay_bridge.guest_id`、`old_rooms.building_id`、`new_rooms.building_id`。目录里 `use_in_join_paths` 仍是 true。星海术语仍是 45，梧桐仍是 26 |
| 去重取值扫描 | `/settings/semantic-compilation` | pass | 开关开着时，`kept.scan_on_rooms.status` 的样本是 open、hold、closed，后两个只出现在前 1000 行之后。开关关掉后回读 `enabled=false`，同样形状的 `scan_off_rooms.status` 样本只有 open。有界抽样仍在，DISTINCT 探测没有补上稀有值。对照后开关已拨回开，回读 `enabled=true` |
| PII 检测 | `/settings/pii` | pass | 开关打开后只摄入一次性库。34 列被扫描，规则在本地标了 2 列：`guest_contact.email` 和 `guest_contact.phone`，都挂了 PII 标签，目录里的样本已清空。模型决定数是 0。不确定的列把列名、表名和描述发给托管模型，载荷里没有样本值；这次模型返回 `guided_json` 400 和 429，32 列停在 review。样本正文没有抄进本记录。开关已关掉，回读 `enabled=false` |
| 一次性库导出范围 | `POST /api/model/export` | pass | 导入前核对：YAML 只有 `database_name: experience_rooms`（两处），没有星海或梧桐的库名。14 个术语、4 条语义边、1 个 SQL 属性。没有 certification，也没有 synonyms。这份文件还没有导入 |
| 一次性库导入 | `POST /api/model/import` | pass | 先 `replace=false`、`embed=false`，再 `replace=true`、`embed=true`。两次都是 200，范围里的对象全部 skipped，没有新建。星海术语仍是 45，梧桐仍是 26 |
| 导入后再导出 | `POST /api/model/export` | pass | 再次导出仍是 14 个术语、4 条语义边、1 个 SQL 属性，库名仍只有 experience_rooms。certification 和 synonyms 两次导出都没有，这是导出缺口，不是导入失败 |
| 管理员令牌 | `POST /api/api-tokens` | pass | 签发后用 `x-api-key` 调用 `GET /api/terms`，返回 200。撤销后再调用返回 401。令牌正文没有写入本记录 |
| viewer 令牌 | `x-api-key` | pass | 同一枚 viewer 令牌导出模型返回 403。用它再签发令牌返回 403，正文写着必须从已登录会话管理令牌，不能用 API 令牌 |
| MCP 进程 | `localhost:3003` | pass | 进程对着 `http://localhost:3000` 监听 3003，没有改用户的 MCP 配置。官方 Python 客户端在发现阶段失败：资源地址写成 `127.0.0.1` 时与公告的 `localhost` 不一致；改成 `localhost` 后又报授权服务器签发者不匹配，`http://localhost:3000/api/auth` 对不上 `http://localhost:3000/`。之后按公告的端点完成注册和授权，3003 接受了这枚会话：用户信息 200，就绪检查 `ready=true`，三个库都在 |
| MCP 同意与回跳 | `/oauth/consent`、`/oauth/handoff` | pass | 同意页标题是 Authorize MCP access，点了 Authorize。这一下浏览器被带到回环回调，没有停在 Thank You，也没有进入回跳页。同一客户端再次授权时，地址被改写成 `/oauth/handoff`，页面是 Thank You，正文是 Authentication successful。回调已被取走。令牌正文没有写入本记录 |
| MCP 九个只读工具 | `localhost:3003/mcp` | fail | 按文档顺序调用了九个工具。`check_readiness` 就绪。`search_terms` 命中 Recharge Order。`get_term` 读回这个名称。`get_term_columns` 返回 10 条。`get_term_sql_attributes` 返回 Successful Recharge Order Amount 和 Successful Recharge Order Filter。`get_sql_attribute` 读回前者，表达式长度 78。`describe_table` 返回 queries、terms、terms_total。`check_answerable` 两次都是 ReadTimeout，MCP 对这条普通读取的超时是 30 秒 |
| MCP 没有写入工具 | 工具列表 | pass | 列表只有 `ask_question`、`check_readiness`、`describe_table`、`check_answerable`、`get_sql_attribute`、`search_terms`、`get_term`、`get_term_columns`、`get_term_sql_attributes`。没有编译、导入或术语写入 |
| MCP 提问 | `ask_question` | pass | 问题是「星海有多少鲸鱼玩家？」。返回的回答说明这是在计 `player_type = 'whale'`。SQL 是 `SELECT COUNT(*) AS whale_player_count FROM identity.players WHERE player_type = 'whale'`。结果一行，`whale_player_count` 为 40。推理是检索、试跑和提交终稿这几步。更早一次同题的工具正文写着当前环境不能执行，分析表里那一行的 SQL 长度是 0 |
| 分析页 | `/analytics` | pass | 管理员打开后，表头是 Timestamp、User、Source、Question、Reasoning、SQL，共 89 行。新的三行都是这句鲸鱼玩家问题，来源 `api`，其中一行带上面的 SQL。点 Download 得到 `auto-ontology-analytics-2026-12.csv`，89 行数据，三行同题，一行有 SQL。viewer 打开 `/analytics` 返回 307，位置是 `/chat`；`GET /api/analytics` 返回 403 |
| Kumo | 环境变量 | not-enabled | `KUMO_RFM_API_URL` 和 `KUMO_RFM_API_KEY` 没有配置，后端进程环境里也没有。这一轮没有上传业务表或一次性库 |
| 删除一次性连接 | `DELETE /api/connections/experience_rooms` | pass | 返回 200。连接列表只剩 `starsea_gaming` 和 `wutong_coffee`。临时 viewer 已删除，用户只剩管理员。令牌列表和邀请列表都是空的。分区只剩原来的 test-zones，规则列表是空的。临时标签此前已删除；PII 检测留下的 PII 标签还在。容器里的源库 `experience_rooms` 没有在这一步删除 |
| 语义层重置 | `/settings/semantic-compilation` | pass | 页上写着 Deletes the semantic layer for every database, and rebuild it from scratch。点 Reset 后确认框标题是 Reset Semantic Layer，正文是 This deletes the semantic layer and a rebuild will be triggered。点了 Cancel。状态仍是 `running=false`，最近成功 `2026-12-02T05:10:32.244466+00:00`，没有失败，开关仍开着 |
| Helm 与 Compose 重装 | 先前环境盘点 | not-enabled | 这一轮仍是原来的三个开发进程：网页 3000、后端 3101、采集 3102。没有改用 Helm，也没有重跑 Compose。没有再启动一套服务 |
| `CONNECTION_STRINGS` 优先级 | 环境变量与 `GET /api/connections/source` | not-enabled | 变量仍未设置，来源接口仍是 `false`。优先级只有在变量有值时才能比较，这一轮没有配 |
| 非 PostgreSQL 连接器 | 先前的连接向导 | not-enabled | 向导能列出 Kyuubi、ClickHouse、Databricks、HeavyDB、MySQL、Snowflake、Trino，以及没有出现的 DuckDB、SQLite。本机没有这些实例，这一轮没有新建连接 |
| CLI 帮助的副作用 | 先前的模块入口 | fail | 先前记录：`python -m auto_ontology.semantic --help` 只打印帮助。`python -m auto_ontology.server --help` 会去绑定端口。`python -m auto_ontology.ingestion_service --help` 在端口占用后仍继续采集和嵌入。3101 和 3102 正被占用，这一轮没有再运行这三个入口 |
