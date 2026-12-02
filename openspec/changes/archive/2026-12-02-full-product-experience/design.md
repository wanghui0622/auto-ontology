# Design

## Context

See proposal.md for why this experience exists. The instance under test is the already-running 1.3.0 development process: web `localhost:3000`, backend `127.0.0.1:3101`, ingestion `127.0.0.1:3102`. MCP port 3003 is closed. The catalog already holds StarSea (45 tables) and Wutong (26 tables), 71 terms, and 120 in-database semantic edges. `CONNECTION_STRINGS` is unset, so ingestion and answering both use UI connections. PII detection is off. Kumo is unset. One admin user exists. Vault is unset, so connection secrets sit in catalog JSON.

Reset rebuilds every database's semantic layer. Import `replace` deletes semantic objects that are in the databases named by the payload and absent from it; it does not by itself delete another database's terms. A term is removed only when every table it represents is inside the imported databases.

## Goals / Non-Goals

**Goals:**

- Walk every coverage-set point through the entry a user would use, and write one outcome.
- Keep StarSea and Wutong connected and compiled for the whole pass.
- Trigger compiler branches the current catalogs cannot trigger, on one disposable PostgreSQL.

**Non-Goals:**

- Changing product code, migrations, or `.env`.
- Reinstalling via Helm or Compose.
- Confirming instance-wide reset.
- Importing a StarSea or Wutong payload with replace enabled.
- Editing the operator's user-level MCP configuration.
- Enabling grep, Kumo, Vault, or SSO by writing new secrets into the environment from this change.

## Decisions

### Evidence is one new evaluation record

Write `docs/auto-ontology-evaluation/11-full-product-experience.md`. Leave `00` through `10` as the previous pass. The new file is a ledger: feature point, entry used, outcome, and a short observation. No screenshots of secrets.

Alternative: keep the ledger only under this change directory. Rejected because the previous evidence already lives in `docs/auto-ontology-evaluation/`, and reviewers look there.

### Order is non-destructive, then disposable, then scoped import

```
  StarSea + Wutong, read and small edits
           |
           v
  export backup of both business databases
           |
           v
  disposable PostgreSQL: ingest, compile, PII, import
           |
           v
  viewer, token, MCP, analytics
           |
           v
  remove disposable connection, viewer, and tokens
           |
           v
  open Reset, record the warning, do not confirm
```

Small edits on StarSea or Wutong are allowed when they are reversible and are not reset: one term description, one column attribute, one measure created for the chat check, one acronym, one custom prompt. Each is restored or deleted before the pass ends, except a description change that the ledger needs as evidence; that change is named in the ledger so it is not mistaken for compiler output.

Alternative: make a second deployment and do every mutation there. Rejected for this pass because the stated subject is the instance that already holds both business catalogs. A second deployment would hide the cross-database behavior this catalog actually has.

### The disposable database is the only place that gains a connection

Create one new PostgreSQL, not a schema inside StarSea or Wutong. Minimum contents:

- a base table and a view over it
- `OLD_ROOMS` and `NEW_ROOMS` with the same columns, so term-family grouping has a prefixed pair
- two tables whose key-like columns overlap in value and have no declared foreign key
- a bridge table between two parents
- a query-history source the PostgreSQL connector actually reads, with at least one stored join
- a column whose name and samples are an email or phone number, used only while PII detection is on

Connect it from Settings with a schema allowlist and both table regexes, deny winning. Compare distinct-value scanning on that database only. Turn PII on, let that database ingest, then turn PII off. Delete this connection at the end.

Do not run `python -m auto_ontology.ingestion_service` or `python -m auto_ontology.server` while 3101 and 3102 are in use. The earlier pass already showed those entry points start the service, including on `--help`. Record that as prior observation. `semantic` module help is safe to print because it does not start a service.

### Import payload is filtered before it is sent

Export all databases first and keep that file as a backup, outside the ledger. Later, export only the disposable database and import that file. Before the request, check that the YAML data layer names only the disposable database. Run `replace=false`, then `replace=true`, and run `embed=false` and `embed=true` across those attempts. Read StarSea and Wutong term counts before and after. If the counts move, stop and treat the pass as failed; do not try to repair with a full replace import unless the operator explicitly confirms that repair outside this change.

Reset stays a UI observation. The control and its copy are part of the coverage set. Confirming it is not.

### MCP is a side process, not a client-config edit

Start `auto-ontology-mcp` with `AUTO_ONTOLOGY_API_URL=http://localhost:3000` for this pass. Sign in through the browser consent and handoff pages. Call `check_readiness`, `search_terms`, `get_term`, `get_term_columns`, `get_term_sql_attributes`, `get_sql_attribute`, `describe_table`, `check_answerable`, then `ask_question`. Stop the process afterward. Connecting Cursor by writing `~/.cursor/mcp.json` is out of this change.

### Viewer and tokens are temporary principals

Invite one viewer, accept the link in a separate browser session, and delete that user at the end. Mint one admin token and one viewer token. Use them only as the gateway header. Revoke both before the pass ends. Do not copy the token into the ledger, the shell history of the ledger, or this change's files.

### Chart and question choices are concrete

Reuse the previous 23 questions only as regression probes for StarSea execution, Wutong execution, the defined measure, the ambiguous order count, and the follow-up. Add the smallest extra prompts that ask for a bar, horizontal bar, line, area, grouped bar, delta, KPI, and line carousel, each inside a conversation so a chart step is allowed. One one-shot request without `conversation_id` checks that the chart step is absent. Visualization is turned off for one question and restored. SQL timeout is lowered for one slow query and restored to 30 seconds.

### Defects are recorded, not fixed

Apply of this change writes the ledger and the disposable-database notes inside it. It does not open a product patch. A follow-up change can pick up fails.

## Risks / Trade-offs

- [Reset or a full replace import destroys both business ontologies] → The pass never confirms reset and never posts a payload that names StarSea or Wutong with replace enabled. An early full export sits aside as a backup and is not imported by this change.
- [A third database still cannot produce query history] → The ledger marks that branch not-enabled and names which history source the connector reads. It does not invent history rows in the catalog by hand.
- [PII or embeddings send samples to the configured NVIDIA model endpoint] → PII is enabled only on the disposable database. The ledger records that samples leave the machine and does not quote the samples.
- [Chat and compile are slow and can be interrupted] → One question at a time. Wait for `[DONE]` before the next turn. Do not start a second compilation while status says running.
- [Incremental compile skips tables that already have terms] → Dormant branches are judged on the disposable database's first compile, not on a recompile of StarSea.
- [Default join selection is recomputed on every compile] → After noting a chosen join on the disposable database, one more compile records whether that choice stuck. The outcome may be fail against "edits are kept" without being an operator error.

## Migration Plan

No schema or service migration. Rollback of the pass itself is local cleanup: delete the disposable connection, the invited user, and the tokens, and restore any temporary acronym, prompt, timeout, visualization, PII, and compilation switches. StarSea and Wutong are not restored because this change does not replace them. If an operator later confirms a mistaken reset, restoring them is a separate, explicit replace import of the backup file, not part of this change.

## Open Questions

None. Prompt wording for a specific chart type can vary at execution time as long as each type is requested and the outcome is recorded.
