# Ossie 导入导出

导出时间 2026-11-26 00:37（UTC+8）。三次 `POST /api/model/export` 都是 200。文件留在本机临时目录，没有写入仓库。没有调用 `POST /api/model/import`。

导入的 `replace` 默认是 true。实现会在写入前删掉本次载荷没有覆盖到的语义对象。导出的 Term 不含认证标记，同义词键也不在。把这份文件导回当前目录，可能删掉没有完整往返的对象，并且认证状态回不来。当前实例没有第二套目录可做隔离导入，所以导入停在这里。

## 三次导出

| 请求 | 响应 | 大小 |
| --- | --- | --- |
| `format: auto_ontology` | `application/x-yaml` | 432,280 字节 |
| `format: ossie`，`include_ontology: false` | `application/x-yaml` | 567,971 字节 |
| `format: ossie`，`include_ontology: true` | `application/zip` | 156,479 字节。内有 `semantic_model.yaml`、`ontology.yaml`、`mapping.yaml` |

原生 YAML 不含 password 字段。数据库条目只有 id、dialect、schemas。两个 dialect 都是 postgres。

## 原生 YAML 对得上目录的部分

- 12 个 schema、71 张表、586 列。
- 物理外键 121 条。语义外键 120 条，与目录一致。
- Term 71、Concept 71。
- 手工 SQL 属性 1 条，表达式是 `SELECT SUM(order_amount) FROM payment.recharge_orders WHERE status = 'success'`。table、sql、bridge_table 三类是 0。
- 自定义分析 0。joins 列表是 0。
- 第六阶段写的 Order 描述在文件里。仍为空的描述还有 10 个：Campaign Channel、Character Attribute、City、Game Event、Game Server、Order Item、Payment、Product Item、Shift、Stored Value Ledger。

Term 对象的键是 id、name、description、represents、columns_attributes。没有 `description_certified`、`name_certified`、`synonyms`。指标对象也没有 `certified`。描述正文能导出，认证状态不能。

## Ossie YAML 表达了什么

版本 `0.2.0.dev0`。71 个 dataset，121 条 relationship。抽到的一条是 `coupon` 到 `order`，用的是物理外键两端，不是「120 条语义边、缺活动奖励那一条」这个区分。

成功充值指标出现在 dataset 字段 `successful_recharge_order_amount` 上。Ossie 表达式只有 `SUM(order_amount)`，过滤 `status = 'success'` 的完整语句放在 `NVIDIA_AUTO_ONTOLOGY` 的 custom extension 里。只读 Ossie 表达式的一方会丢掉成功状态这个口径。extension 里的 JSON 有 id、完整 SQL、`sql_source: manual` 和 term_id，没有 certified。

第六阶段的 Order 描述也在 Ossie 文件里。`description_certified` 这个字符串不在文件里。

`include_ontology: true` 的 `ontology.yaml` 有 71 个本体条目，和 Term 数相同。`mapping.yaml` 只有 323 字节，内容是本体文件和语义模型文件的互相引用，没有列级映射。列映射留在 semantic model 的字段上。

## 往返会丢掉的信息

- 认证标记。
- 同义词。当前本来就是空的，导出结构里也没有这个键。
- Ossie 标准表达式上的指标过滤条件。完整 SQL 只在 NVIDIA 扩展里。
- 语义边和物理外键的差：Ossie relationship 是 121 条物理边。
- 列属性描述更新后的向量，本来就不在 YAML 里。

这些差别是对照导出文件和当前目录得出的，不是一次导入后再导出的结果。
