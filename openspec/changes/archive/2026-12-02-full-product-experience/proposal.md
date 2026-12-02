# Proposal

## Why

上一轮评测只对运行中的 Auto-Ontology 1.3.0 做了接口抽查：界面没逐页点过，治理写路径、MCP、令牌、只读角色，以及视图、查询历史、Term family 这些默认不触发的编译分支都没有真实操作。现在需要一次覆盖全部功能点的体验，把每个点记成通过、失败、产品不支持或环境未启用，避免把「没点到」写成「没有这个功能」。

## What Changes

- 新增一套完整体验程序，按界面、目录、术语、探索、发现、指标、分析、问答、设置、身份与治理、导出、第三库编译分支、PII、预测、令牌与 MCP、导入与重置的顺序走完产品表面。
- 每个功能点都要有一次真实操作和一条结果。上一轮已经证明做不到的能力（同义词不可写、语义边不可改、跨库 SQL 不能执行、图表事件内容为空）要再走一遍并记下界面表现，跳过不算完成。
- 星海与梧桐的现有目录在得到明确确认之前保持不动：不重置语义层，不对当前目录做 `replace=true` 的导入，不删除这两条连接。
- 视图、查询历史、Term family、非声明外键推断、桥表指标这些休眠分支，用一个可丢弃的第三个 PostgreSQL 触发。
- Helm、Compose 重装、Vault、除 PostgreSQL 以外的连接器、SSO 和 Kumo 在本机没有条件时记为未启用，不假装已经体验过。
- 本变更不修改产品源代码。执行阶段只产生体验记录。

## Capabilities

### New Capabilities

- `product-experience`: 对正在运行的 Auto-Ontology 做一次不漏功能点的上手体验，并为每个功能点留下可核对的结果。

### Modified Capabilities

- 无。仓库里还没有已发布的能力规格，这次也不改变产品行为。

## Impact

- 影响的是体验记录，不是 `auto_ontology/` 或 `frontend/` 的实现。
- 对象是本机开发进程：界面 `localhost:3000`，后端 `3101`，采集 `3102`。MCP `3003` 目前没有进程。目录库里已有星海 45 张表、梧桐 26 张表、71 个 Term。
- 执行时会调用现有网关、界面和管理员会话；签发令牌、邀请用户、第三库连接和隔离导入都作用在可丢弃对象上。
- 官方文档（`docs/architecture.md`、`docs/使用教程.md`、`docs/mcp.md`、`docs/authentication.md`、`docs/connections.md`、`docs/conversation-api.md`）和 `docs/auto-ontology-evaluation/` 是覆盖范围的依据。上一轮矩阵里标成未测或未启用的行，这次必须补上或明确记为未启用。
