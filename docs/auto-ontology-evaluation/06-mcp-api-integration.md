# MCP、REST 与 CLI

检查时间 2026-11-26 00:40（UTC+8）前后。

## MCP

`127.0.0.1:3003` 拒绝连接。用户目录下没有 `~/.cursor/mcp.json`。没有改这份全局配置，也没有另起 MCP 进程。

部署本身能当授权服务器：`GET http://127.0.0.1:3000/.well-known/oauth-authorization-server` 返回 200。`docs/mcp.md` 要求客户端把 URL 指到 `…/mcp`，由使用的人在浏览器登录。服务器不保存数据库口令，调用权限等于登录者的权限。当前没有 OAuth 客户端记录，本轮没有走完浏览器登录。

代码里的只读工具和它们对应的网关路由是：

| 工具 | 路由 | 本轮是否用网关打过 |
| --- | --- | --- |
| `check_readiness` | 编译状态加连接是否可用 | 用过 `GET /api/semantic-compilation/status`，`calculated: true` |
| `search_terms` / `get_term` | `GET /api/terms`、`GET /api/terms/{id}` | 用过 |
| `get_term_columns` | `GET /api/terms/{id}/column-attributes` | 用过，商城 Paid Amount |
| `get_term_sql_attributes` / `get_sql_attribute` | Term 下的指标和 `GET /api/sql-attributes/{id}` | 用过。未带范围的 `GET /api/sql-attributes` 在第一阶段是 405 |
| `describe_table` | `GET /api/exploration/tables/{id}/details` | 第三阶段用过，查询历史为空 |
| `check_answerable` | `POST /api/question-entity-coverage` | 第四阶段五题都返回 200 |
| `ask_question` | `POST /api/chat/completions` 的 SSE | 第四、五、六阶段都用过 |

因此 Cursor 里的 Agent 目前不能直接通过 MCP 调用这套本体。同一批读操作可以用登录后的网关完成。MCP 没有写工具，改 Term 和指标必须走网关。

## REST

公开契约在 `docs/openapi/auto-ontology-api.json`。客户端应打 `http://127.0.0.1:3000`。FastAPI 在 `127.0.0.1:3101`，它信任调用方自己填的用户头，本评估没有把它当数据接口。

实际打通过的面：

- 身份：`POST /api/auth/sign-in/email` 返回 200，角色是 admin。`GET /api/api-tokens` 返回空列表。没有签发令牌。
- 本体读：Term、列属性、指标、探索图、Term 路径、编译状态。
- 本体写：Term 描述、列属性描述、指标创建和认证。只送同义词时 422。语义边没有写路由。
- 问答：`POST /api/chat/completions`，带 `conversation_id` 才会尝试图表。
- 覆盖：`POST /api/question-entity-coverage`。
- 模型：`POST /api/model/export`。没有调用导入。
- 配置：`GET /api/configurations/pii-detection` 返回 `{"enabled": false}`。

这些路由适合自动化，前提是调用方持有会话或令牌，并且写操作避开导入的默认覆盖和编译 reset。

## CLI

仓库没有单独的命令集合。入口是 Python 模块。

| 命令 | 实际行为 | 是否适合拿来自动化 |
| --- | --- | --- |
| `python -m auto_ontology.semantic --help` | 打印帮助。真正编译必须给 `--database-name`。本轮没有带库名运行 | 可以编进流水线，但是会编译指定库 |
| `python -m auto_ontology.server --help` | 不停留在帮助。进程去绑定 `0.0.0.0:3001`，端口已被占用后退出 | 不适合当帮助命令 |
| `python -m auto_ontology.ingestion_service --help` | 同样直接启动。绑定 `0.0.0.0:3102` 失败，启动任务仍继续 | 不适合当帮助命令 |

第二次命令在绑定失败之后仍然采集了两个库，并把表和列重新嵌入到 NVIDIA 托管接口，然后开始语义编译。表访问数是 0。概念解析刚打到模型就被停掉。`semantic_compilation_history` 因此多了一行 id 7，`status` 为空、`finished_at` 为空。正在服务的采集进程没有被停。编译状态接口仍是 `running: false`，最近成功时间仍是 2026-11-25 15:53（UTC+8）。人工描述、描述认证和已认证指标都还在，Concept 仍是 71，语义外键仍是 120。
