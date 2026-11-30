# 梧桐咖啡经营库

面向 Auto-Ontology 的连锁咖啡示范库。与星海互动分开：独立 Compose、独立端口、独立只读账号。

本目录只建业务库和说明，不改 Auto-Ontology 源码，也不在编译前手工建术语。

## 启动

```bash
cd wutong-coffee
cp -n .env.example .env
docker compose up -d
python3 -m pip install -r requirements.txt
python3 scripts/seed_database.py
python3 scripts/verify_readonly_access.py
python3 -m pytest -q
```

默认 `127.0.0.1:5434`，库名 `wutong_coffee`。星海仍在 `5433`。两个库可以同时开着。

结构重置：

```bash
./scripts/reset_database.sh
python3 scripts/seed_database.py
```

## 库里有什么

六个 schema，26 张表。枢纽是 `member.members.member_id` 和 `org.stores.store_id`。

| Schema | 内容 |
|---|---|
| `org` | 品牌、城市、门店、员工、班次 |
| `member` | 会员、等级、储值账户、储值流水、积分、优惠券 |
| `catalog` | 原料、饮品、规格、配方 |
| `trade` | 订单、明细、支付、退款 |
| `supply` | 库存、进货、损耗 |
| `channel` | 外卖平台、平台门店、月结 |

数据窗口是 2025-11-22 到 2026-11-22（UTC），种子 `20251124`。12 家门店，600 名会员。

会员 `mobile_phone` 是 E.164。`+8613900000001` 到 `+8613900000080` 预留给以后和星海玩家对齐。星海 `identity.players` 目前没有这一列，这次不改星海，也不建跨库身份桥。

## 接到 Auto-Ontology

用只读账号再建一条连接，不要替换星海那条，也不要设置 `CONNECTION_STRINGS`。参数见 [`docs/auto-ontology-connection.md`](docs/auto-ontology-connection.md)。

金标准在 [`sql/analytics-workload.sql`](sql/analytics-workload.sql)，题目和数字在 [`docs/analysis-questions.md`](docs/analysis-questions.md)。
