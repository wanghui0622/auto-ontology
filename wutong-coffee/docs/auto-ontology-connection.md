# 接到 Auto-Ontology

梧桐库和星海库同时留给 Auto-Ontology。各自一条只读连接。

| | 星海 | 梧桐 |
|---|---|---|
| Host | `127.0.0.1` | `127.0.0.1` |
| Port | `5433` | `5434` |
| Database | `starsea_gaming` | `wutong_coffee` |
| User | `starsea_readonly` | `wutong_readonly` |

密码在本目录 `.env` 的 `WUTONG_READONLY_PASSWORD`，不要写进 Auto-Ontology 的 `CONNECTION_STRINGS`。已经有界面连接时，环境变量会让抽取忽略界面里的源库，星海和梧桐会只剩变量里的那一条。

在 **Settings → Connections** 新增 PostgreSQL，填上表，Test Connection 后保存。Postgres 的测试结果里 schema 列表可以是空的，保存后抽取会扫描这六个 schema：`org`、`member`、`catalog`、`trade`、`supply`、`channel`。

示例请求体：`config/auto-ontology-connection.example.json`。

语义编译一个开关会按库分别跑。Data 里展开 `wutong_coffee`。Exploration 的数据库筛选选这个库。Chat 没有选库控件，问门店、储值、外卖结算时才会落到这套库；问玩家、充值、钻石会落到星海。生成 SQL 里出现 `trade.`、`member.`、`org.` 就是梧桐。

这次不要为了跨业务分析去连表。一次提问只能打一个库。身份桥以后再放到一个单独的分析库里。
