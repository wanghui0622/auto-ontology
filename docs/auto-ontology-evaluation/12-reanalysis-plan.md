<!--
SPDX-FileCopyrightText: Copyright (c) 2026, NVIDIA CORPORATION & AFFILIATES.
All rights reserved.
SPDX-License-Identifier: Apache-2.0
-->

# 再分析计划

对照基准是 `docs/auto-ontology-evaluation/` 的 00 到 11。那次实例是本机开发进程：网页 `localhost:3000`，后端 `3101`，采集 `3102`，Alembic `0b6f3c2a9d14`，版本号 1.3.0。

这次要分析的代码是上游 `a2627376`（2026-12-01，合入 `f0d2dc4b`）。版本号仍是 1.3.0。Alembic 头是 `8d94b61ac2f0`。中间约 239 个提交。星海、梧桐和上次的评估文档保留。

启动改为上游单机推荐方式：仓库根目录 `docker compose up -d --build`。网页 3000，API 3001，采集 3002，pgAdmin 5050，目录库 `POSTGRES_PORT`。Helm 是 Kubernetes 上的正式安装，本机没有集群，这一轮不用 Helm。不用 `uvicorn --port 3101`，也不用 `python -m auto_ontology.ingestion_service` 当启动命令。操作步骤在 `docs/使用教程.md`。

这一轮仍不改产品源代码。结果只记 pass、fail、unsupported、not-enabled。不记录口令、密钥、令牌或直接标识样例。上次已经证明、而这批提交没有改到的行为，做一次回归确认，不重新铺开 23 题。代码已经变了的行为，按下面的清单重测。没有在新进程上跑过的结论，不写进新的分数表。

## 0. 先处理目录库修订，再启动

现有目录库停在 `0b6f3c2a9d14`（add concepts，父修订 `caee572fa81c`）。这条迁移文件已随 Concept 层回退删除。当前图从 `caee572fa81c` 分出两条：`a1c7e3f20b94`（对话表）和 `a7c3e9f1d204`（术语生成状态），在 `8d94b61ac2f0` 汇合。

`docker compose up` 会跑 `auto-ontology-migrate`。修订号不在图里时，这个任务失败，API 和网页不会起来。

做完下面几步再启动：

1. 确认宿主机 3000、3001、3002、5432、5050 空闲。3001 和 3002 上次被另一套容器占用。
2. 停掉仍在听 3101、3102 的旧开发进程。不要对正在占用端口的采集模块执行 `--help`。
3. 备份目录库卷。星海容器 `5433`、梧桐容器 `5434` 不备份进这一步，也不要 `down -v`。
4. 只读记下 `alembic_version`、concept 相关表、`join_path_edge` 是否还在。新代码不读 Concept。
5. 把修订从已删除的 `0b6f3c2a9d14` 接回仍在图里的 `caee572fa81c`，并处理 Concept 回退留下的表和视图。接好之后才允许 `alembic upgrade head`。不要在修订仍是 `0b6f3c2a9d14` 时执行 `docker compose up`。
6. `.env` 里不再设置 `PYTHON_API_URL`、`INGESTION_PORT`，也不把 `INGESTION_SERVICE_URL` 指到 3101 或 3102。容器网络里的地址由 `docker-compose.yml` 覆盖。
7. 启动：

```bash
docker compose up -d --build
docker compose ps -a
```

通过标准：两个 migrate 任务 `Exited (0)`；网页、API、采集为 running；`GET http://localhost:3000/api/health` 为 200；健康信息里的迁移是 `8d94b61ac2f0`，不是 `0b6f3c2a9d14`。浏览器只开 `http://localhost:3000`。

业务库保持上次的连接方式：界面里的连接，`CONNECTION_STRINGS` 继续不设。不删除 `starsea_gaming` 和 `wutong_coffee`。不点 Reset Semantic Layer，直到本计划最后一项。

## 1. 确认上次结论里不该变的部分

每项只做一次调用或一次页面操作。

| 项 | 怎么验 | 仍成立时怎么记 |
| --- | --- | --- |
| 跨库语义边 | 玩家 Term 到会员 Term 的路径 | 空路径。`merge_semantic_fk` 仍拒绝跨库边 |
| 一条 SQL 两个库 | 校验一条跨库 JOIN，再在 Chat 里问一次跨库问题 | 记下校验结果和有没有执行。上次是校验接受、执行不跨库 |
| 同义词写入 | `PATCH /api/terms/{id}` 只提交同义词 | 422，`No Term fields to update`。Glossary 编辑表单仍没有同义词输入 |
| 语义边写入 | Glossary 和 Exploration 上找关系编辑 | 没有写入口 |
| 列属性只改描述 | 改一条列属性描述后看向量是否更新 | 只改描述不重嵌入。改名称或样例值才会重嵌 |
| PII | Settings → PII Settings | 默认关。不在这一轮打开，除非单独决定 |
| Kumo | 环境变量 `KUMO_RFM_API_URL` | 未配置则记 not-enabled。不上传表 |
| MCP 工具面 | 进程起来之后看工具列表 | 仍是九个只读工具，没有编译、导入、术语写入 |

## 2. 重测代码已经改过的行为

这些项决定新的分数能不能动。默认开关保持上游默认，先记默认行为，再决定要不要单开一轮把开关打开。

| 项 | 默认 | 怎么验 | 通过标准 |
| --- | --- | --- | --- |
| Concept | 已从代码和迁移图删除 | Glossary、Exploration、`GET` 术语详情 | 界面和接口不再提供 Concept。库里残留的 concept 表不被新代码读取 |
| 术语生成状态 | 编译失败时写 `fallback` | 看 Term 的 `generation_status` | 模型生成的是 `generated`。若有占位术语，带 `generation_note` |
| 表级派生指标 | `ENABLE_TABLE_SQL_ATTRIBUTES` 未设置即关 | 编译后数 `source=table` 的 SQL 指标 | 默认关时新增数为 0。不在默认轮次打开 |
| 语义外键重判 | 编译会按新的包含和偶然重叠规则重算 | 不重置。只读现有 120 条边的类型 | 记下物理外键对齐的边还在不在。不主动重编译整库来刷新推断边 |
| 编译失败状态 | 有表失败则整次失败，保留已编译表 | 只读编译历史 | 不制造失败。历史行的状态字段能区分成功和失败即可 |
| `custom_analyses_used` | 问答结果里带阶段 | 用一条已经认证的成功充值指标提问 | 字段含 `retrieved`、`reference` 或 `executed`，不再恒为空 |
| 答案合成 | `TEXT_TO_SQL_REACT_ANSWER_SYNTHESIS` 默认关 | 问一个会执行 SQL 的计数题 | 默认关时答案仍是提交前的草稿。不在默认轮次打开合成 |
| `ask_user` | `TEXT_TO_SQL_REACT_ASK_USER` 默认关 | 问一次含糊的「订单一共有多少笔」 | 默认关时不出现澄清问题。记下是否拒答或写不出 SQL |
| SQL 分析未知表 | 校验应返回 422 | `POST /api/custom-analyses/validate`，SQL 使用 `payment.not_a_table` | 422，正文是解析错误，不是 500 |
| 导入 replace | 匹配项就地更新，已认证字段保持 | 不做 `replace=true` 的整库导入 | 只核对接口权限：replace 需要目录编辑。不把当前目录当往返试验 |
| 图表顺序 | 聚合保持查询行序 | 按玩家类型计数，并指定排序 | 类别顺序与 SQL 行序一致。横向条和差额图若 `content` 仍为空，记 fail |
| 侧栏 | Glossary、设计系统顶栏 | 打开 `/terms` | 侧栏写 Glossary，地址仍是 `/terms` |
| BigQuery | 连接类型存在 | Settings → Connections 的类型列表 | 列表里有 BigQuery。不创建连接，记 not-enabled |
| 连接串脱敏 | 对外载荷去掉口令段 | `GET /api/connections` | 响应里没有数据库口令 |

对话记忆是新层次。本机没有对话语料库。默认轮次只确认：没有对话库时 Chat 仍只查业务库；`retrieve` 的 `purpose=conversation` 默认不开启。不接入转录，记 not-enabled。

## 3. 问答抽查

不重跑全部 23 题。用上次有明确对错的 6 条，外加上次失败的 3 条。

必须重问：

1. 星海玩家人数，按类型分组。上次执行且与源库一致，并曾画出柱状图。
2. 鲸鱼玩家人数。上次 KPI 为 40。
3. 按月成功充值金额。上次折线图有内容。
4. 梧桐会员人数。上次未执行 SQL，回答给出 600。
5. 梧桐储值账户数。上次修正描述后仍未执行。
6. 「订单一共有多少笔」。上次没有列出四类订单。
7. 成功充值金额，明确要求使用已认证指标。上次第一次被改写，`custom_analyses_used` 为空。
8. 玩家到会员的跨库问题。上次没有跨库 SQL。
9. 同一会话追问「那其中实付最高的是哪一家」。上次写不出查询。

每条记下：是否执行 SQL、库名、与源库是否一致、`custom_analyses_used` 的阶段、图表 `content` 长度和类型。源库只做计数核对，不导出明细。

## 4. MCP

采集和 API 起来之后，再按 `docs/mcp.md` 启动 MCP，URL 指到 `http://localhost:3000/mcp`。不改用户全局 MCP 配置文件。

1. `GET http://localhost:3000/.well-known/oauth-authorization-server` 返回 200。
2. 核对签发者与资源地址是否仍不一致。上次是签发者 `http://localhost:3000/api/auth` 对不上公告的 `http://localhost:3000/`。
3. 同意页走完后，按顺序调用九个只读工具。`ask_question` 用第 3 节里已经对过源库的鲸鱼玩家人数。
4. 工具列表里没有写操作。

## 5. 分数

只在第 0 到第 4 节都有记录之后，另写 `13-reanalysis-results.md`。六项仍分开，不合成总分：功能完整度、本体自动化、跨库语义融合、本体质量与治理、Agent 查询、商业化可用性。

写分数时单独注明默认开关。派生指标、答案合成、`ask_user`、fanout 检查、空结果检查在默认关闭时，不把「代码里有这段」写成「这一轮已经生效」。

## 6. 这一轮明确不做

- 不打开 PII 检测，不上传样例到新的外部服务做实验。
- 不配置 Kumo，不上传表。
- 不对当前目录做 `replace=true` 导入。
- 不点 Reset Semantic Layer，不删除星海和梧桐连接。
- 不执行 `docker compose down -v`。
- 不把 `--help` 打到 `ingestion_service` 或 `server` 模块上。采集入口仍会启动服务。
- 不手改 Alembic 已发布迁移文件。修订接回只在第 0 步、备份之后进行。
