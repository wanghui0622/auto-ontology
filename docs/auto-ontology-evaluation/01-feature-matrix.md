# 功能体验矩阵

截至全部阶段，2026-11-26 00:45（UTC+8）。只记录已经实际调用过的能力。

| 功能模块 | 功能名称 | 是否支持 | 是否已配置 | 实际执行情况 | 测试结果 | 问题 | 证据 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 部署 | 界面 / 后端 / 采集健康检查 | 是 | 是。界面 3000，后端 3101，采集 3102 | 五个健康端点都返回 200 | 通过 | 3001/3002 被另一套服务占用 | `00-environment-inventory.md` |
| 模型 | 推理、嵌入、重排 | 是 | 是，NVIDIA 托管接口，Key 已填 | 只核对配置，没有另换模型 | 已配置 | 目录文本和后续问答会发到外部模型 | 根目录 `.env` 的模型名和端点主机 |
| 预测 | KumoRFM | 代码有 | 否 | 未上传数据 | 未启用 | 缺 `KUMO_RFM_API_URL` | 环境变量不存在 |
| 安全 | PII 检测 | 是 | 开关关闭 | 目录 `pii_processed` 全 false，Tag 为 0 | 未启用 | 敏感列没有自动标记 | `GET /api/configurations/pii-detection` |
| 接入 | 已有数据库连接 | 是 | 两个 PostgreSQL | 未新建、未删除 | 通过 | 方言字段为空 | `GET /api/datasources/dbs` count=2 |
| 采集 | 表、列、主键、外键 | 是 | 是 | 与源库计数和约束一致 | 通过 | 表中文注释没有进目录 | 第 2 阶段目录核对 |
| 采集 | 视图 | 是 | 源库没有视图 | 目录也是 0 | 通过 | 无 | 源库 `pg_class` |
| 采集 | 查询历史 | 只读活动语句 | 两个库都没有查询仓库 | `sql_query` 为 0 | 没有历史可采 | 不是 `pg_stat_statements` | `postgres.py` 的 `get_queries` |
| 采集 | 表/列向量 | 是 | 是 | 657/657 条有向量 | 通过 | 无 | `vdb.data_objects_layer` |
| 编译 | 语义编译 | 是 | 开 | 最近一次 2026-11-25 15:53 成功 | 通过 | 不重跑已有 Term 的表 | `GET /api/semantic-compilation/status` |
| 编译 | 同义词 | 只从描述提取缩写 | 描述里没有缩写 | 71 个 Term 都是空数组 | 无产出 | 公开接口不能手改同义词 | `PATCH` 仅含 synonyms 时 422 |
| 编译 | 跨表 Concept 合并 | 是 | 是 | 合并数为 0 | 与数据一致 | 钱包和玩家一一对应也没有合并 | 第 2 阶段 |
| 编译 | 语义外键 | 是 | 是 | 120 条，全部对上物理外键，孤儿行 0 | 通过 | `wallet_ledgers.campaign_reward_id` 没进图 | 第 2 阶段 |
| 编译 | 指标 SQL | 能从查询历史或纯桥表生成 | 两者都没有输入 | 编译结果 0 条 | 自动生成为空 | 事实表被标成桥表，但仍生成不出 SQL | 第 2 阶段 |
| 图谱 | 表级图 | 是 | 是 | 71 节点、120 边 | 通过 | 边都在库内 | `GET /api/exploration/graph` |
| 图谱 | 语义图 | 是 | 是 | 71 节点、163 边 | 通过 | 节点载荷没有库名 | `GET /api/exploration/semantic-graph` |
| 图谱 | Term 路径 | 是 | 是 | 玩家到商城订单 4 跳；会员到玩家 0 跳 | 库内通过，跨库不通 | 没有跨库补边的写接口 | `.../terms/{id}/path/{other}` |
| 术语 | 搜索和详情 | 是 | 是 | 名称搜索和全局搜索都返回预期 Term | 通过 | Order 搜索把两个库的订单混在一起 | `GET /api/terms`，`POST /api/search/global-search` |
| 术语 | 修改描述并认证 | 是 | 是 | 登录账号描述从空改为说明一对多，并认证描述 | 通过 | 名称未认证，汇总是 `partial` | `PATCH /api/terms/{id}` 后回读 |
| 术语 | 修改描述后的向量 | 是 | 是 | Term 向量文本从只有名称变为带新描述 | 通过 | 列属性描述不触发重嵌入 | `vdb.semantic_layer` 改前改后 |
| 映射 | 修改列属性描述 | 是 | 是 | Account Status 描述已更新并回读 | 通过 | 向量仍是旧的列描述 | 属性 PATCH 200；向量文本未变 |
| 关系 | 查看 | 是 | 是 | Term 的 `related_terms`、表详情、路径都能读 | 通过 | 表详情只有相关 Term 和已存查询 | 五个概念的回读 |
| 关系 | 修改语义外键 | 未见写接口 | — | `PATCH /api/exploration/edges` 405，`POST /api/semantic-fks` 404 | 当前不能改 | 缺的奖励外键无法在界面里补成边 | 上述状态码 |
| 指标 | 校验、创建、改描述 | 是 | 原先没有指标 | 手工创建 Successful Recharge Order Amount | 通过 | 只认证了定义，没有认证这条指标；PATCH 不能改 SQL | validate 200，create 201，回读 SQL 不变 |
| 血缘 | 表到 Term、查询血缘 | 部分 | 查询血缘没有数据 | 表详情返回相关 Term，查询列表为空 | 部分通过 | 没有列级或编译过程血缘 | `GET /api/exploration/tables/{id}/details` |
| 编译保留 | 人工修改是否挨过一次重编译 | 增量会跳过已有 Term | 未重跑 | 没有调用 reset，也没有再触发编译 | 未做破坏性验证 | 重编译路径会无条件覆盖 Term 描述和同义词 | `fetch_all_tables_without_term`、`upsert_table_term` |
| MCP | 只读工具 | 产品有 | 3003 没有进程，没有 OAuth 客户端 | 未调用 | 未连通 | 不改用户的 MCP 配置 | 端口拒绝连接 |
| API Token | 令牌调用 | 是 | 尚未签发 | 本阶段用的是登录会话 | 未用 Token | 无 | `frontend.apikey` 0 行 |
| 跨库 | 语义关系跨库 | 编译拒绝跨库边 | 两个库都已编译 | 跨库语义外键 0 条。玩家↔会员、商城订单↔销售订单路径都是空数组。玩家→商城订单仍是库内 4 跳 | 当前不支持 | 没有补边的写接口。`merge_semantic_fk_to_column` 在两个库之间直接返回，不写边 | `03-cross-database-test.md` |
| 跨库 | 一条 SQL 同时查两个库 | 执行路由拒绝 | 两个连接器 | 校验接口把 `member.members` JOIN `identity.players` 判为 `valid: true`。五次问答里没有一条已执行 SQL 同时点名两个库 | 校验通过、执行不支持 | 多个连接器时，校验对着合并后的全目录；执行时 `resolve_connector_from_tables` 拒绝跨库表 | validate 200；`connector_routing.py` |
| 跨库 | 数据库原生联邦 | 可以装 FDW | 两个源库都没有 | `postgres_fdw`、`dblink`、外部服务器都是 0。两边 schema 除 `public` 外不重叠 | 当前源库不能互查 | 要在库外做身份同步，或另建联邦 | `pg_extension`、`pg_foreign_server` |
| 跨库 | 同一实体、同一指标、重复客户 | 问答能单库回答 | 是 | 五题都走了网关聊天。只有「完整消费」执行了 SQL，且只打到星海，金额合计 110,927,032 | 没有一次原生跨库结果 | 一题编造了 `player_id → member_id`；完整消费把商城实付说成咖啡实付 | 五次 `POST /api/chat/completions` |
| 检索 | 问题实体覆盖 | 是 | 是 | 聊天前五题均 200。行为题当时 0.6667，问答结束后重读变成 1.0，且多数题只有 1 个候选 | 高分不代表跨库可答 | 覆盖候选和聊天用到的表不一致 | `POST /api/question-entity-coverage` |
| 问答 | 自然语言 23 题 | 是 | 语义层已编译 | 7 题返回并执行了 SQL，16 题没有 `sql_code`。星海聚合题多数对上源库；梧桐题 0 次执行 | 部分通过 | 经常在检索之后改走 information question，并声称没有数据库 | `04-natural-language-query-test.md` |
| 问答 | 使用已定义 SQL Attribute | 检索能提到名称 | 有 1 条手工指标 | 成功充值题的文字提到了指标名，SQL 却另加了游戏过滤，结果 458,348 | 未使用指标表达式 | `custom_analyses_used` 全是空数组 | 同上，A3 |
| 问答 | 图表 | 有图表事件 | 可视化默认开启 | 7 次执行都发出 `charts`，`content` 长度为 0 | 未生成可用图表 | 结果行在 SSE 里，图本身是空的 | 同上 |
| 质量 | 描述修正与认证 | 是 | 是 | 7 个 Term 描述和商城 Paid Amount、成功充值指标已认证 | 通过 | 名称未认证，汇总是 partial；同义词 PATCH 仍 422 | `05-ontology-quality-report.md` |
| 质量 | 修正后重新提问 | 描述会进入下一问 | 是 | 储值账户改为 180；玩家手机号不再改写成会员昵称；指标表达式被复述 | 部分通过 | 三题都没有执行 SQL；手机号样例被说成全表基数 | 同上 |
| 模型交换 | Ossie / 原生导出 | 是 | 是 | 三次导出均 200。原生 YAML 含 71 Term、120 语义边、1 条指标 | 导出通过 | 认证和同义词不在文件里；Ossie 表达式丢掉指标过滤 | `07-ossie-compatibility.md` |
| 模型交换 | 导入 | 是，默认覆盖 | 未做隔离环境 | 没有调用导入 | 未测往返 | `replace` 默认 true，会删除载荷未覆盖的语义对象 | 同上 |
| MCP | 协议调用 | 工具已实现 | 3003 拒绝连接，无用户 MCP 配置 | 未改全局配置，未完成浏览器登录 | 未连通 | 只读工具对应的网关路由已单独打过 | `06-mcp-api-integration.md` |
| API | 令牌 | 有管理路由 | 0 个令牌 | `GET /api/api-tokens` 为空 | 未签发 | 本轮继续用管理员会话 | 同上 |
| CLI | 模块入口 | 三个 `python -m` | 是 | `semantic --help` 只打印帮助。server 与 ingestion 会直接启动 | 采集入口有副作用 | ingestion 在端口占用后仍采集并开始编译 | 同上；历史行 id 7 未完成 |
| 预测 | KumoRFM | 代码有 | 否 | 未上传 | 未启用 | 启用后会把截断数据集发到外部服务 | `.env` 无 Kumo 变量 |
| 安全 | PII | 开关存在 | 关闭 | 配置返回 false；采集日志写明跳过 | 未启用 | 样例仍进入描述、向量和回答 | `08-security-and-governance.md` |
| 编译保留 | 已有 Term 的增量编译 | 跳过已有表 | 意外触发了一次 | 日志为 0 张表。认证描述和指标仍在。Concept 71，语义边 120 | 表级生成跳过 | 进程在概念解析中被停掉，历史行未完成 | 同上 |
