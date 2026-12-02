# Spec Delta

## Purpose

对正在运行的 Auto-Ontology 做一次不漏功能点的上手体验，并为每个功能点留下可核对的结果。

## ADDED Requirements

### Requirement: Every feature point has one recorded outcome

The experience MUST record exactly one outcome for every feature point in the coverage set. A feature point with no outcome is incomplete. The coverage set is the product surface below, including behavior the product refuses.

The coverage set MUST include:

- Runtime: web health, backend health, backend liveness, ingestion health, ingestion liveness, email sign-in, disabled self-service sign-up, sign-out, and pgAdmin when it is listening
- Connections: list, test, create, update, and delete; schema allowlist; table allow and deny regex; the UI engine list; `CONNECTION_STRINGS` source flag; Vault credential storage when configured
- Catalog: database, schema, table, and column browsing; primary and foreign keys; samples, distinct values, formats, and uniqueness; view versus base table; query history; editing descriptions of database, schema, table, and column nodes
- Compilation: enable and disable, status and history, distinct-value scanning, incremental compile that keeps existing terms, the 24-hour schedule as reported by status, term families, inferred semantic foreign keys, default join selection, attachment of unmatched foreign-key columns, SQL attributes suggested from query history, bridge-table SQL attributes that use rerank, and instance-wide reset as a control that is not confirmed
- Glossary: search, detail, description edit, rename, name certification, description certification, partial certification, column-attribute edit and certification, synonym editing, and owner-group editing
- Exploration: table graph, semantic graph, database filter, zoom and hover, in-database and cross-database term paths, table details, column details, column-attribute details, SQL-attribute details, stored-query details, node relationships, and zone markers
- Discovery: global search, object, description, synonym, tag, database, and untagged filters, tab counts, and saving a rule from a hit
- Measures and analyses: SQL-attribute validate, create, metadata patch, expression replace, description suggestion, certification, and delete; SQL analysis create, validate, edit, delete, and deep link; PQL analysis create, edit, delete, and deep link; a question that asks the agent to use a defined measure; a question that names a saved analysis
- Chat: semantic-layer-not-ready empty state, conversation create, rename, and delete, focus link, one-shot request, multi-turn follow-up, overlapping-request conflict, cancel, resume, stream event types, information question, calculation question on each connected business database, ambiguous question, result table, each chart type the UI can render, chart CSV export, visualization off, SQL timeout, custom prompt, glossary acronym, cross-database question, and entity-coverage preflight
- Agent limits that are off by default, including the grep tool, recorded without turning them on
- Settings for semantic input: glossary acronyms and custom prompts, created and then removed
- Identity: invite, accept invite, edit user, reset password, delete user, groups, admin and viewer roles, zone create, edit, status, and delete, tag create, rename, attach, detach, and delete, rule create, rename, and delete, and the SSO settings page
- API tokens: create, call, owner binding, revoke, and the refusal to mint a token from a token
- MCP: process reachability, browser sign-in through consent and handoff, the nine read tools, the absence of write tools, and `ask_question` returning answer, SQL, rows, and reasoning
- Analytics: the usage table and CSV export, including a viewer being refused
- Model interchange: native export of all databases, native export of one database, Ossie export, import of a disposable-database payload with replace off and on, embed off and on, and round-trip counts
- CLI module entry behavior, without starting a second server or ingestion process while those ports are already in use
- Deployment capabilities that need another environment: Helm, Compose reinstall, `CONNECTION_STRINGS` precedence, Vault, non-PostgreSQL connectors, SSO login, connection-level SSO federation, and Kumo prediction

#### Scenario: The record is complete

- **WHEN** the experience record is reviewed
- **THEN** every feature point in the coverage set has exactly one outcome

#### Scenario: A refused capability is still covered

- **WHEN** the product refuses a capability, such as writing synonyms, editing a semantic edge, or executing SQL across two databases
- **THEN** the record outcome is unsupported and describes what the operator actually observed

### Requirement: Outcomes use a closed vocabulary

Each recorded outcome MUST be one of pass, fail, unsupported, or not-enabled. Pass means the operation behaved as the product documents. Fail means it was attempted and did not. Unsupported means the product has no working path for that operation. Not-enabled means this environment cannot host it. The record MUST NOT leave a feature point blank, and MUST NOT use a skipped point as a pass.

#### Scenario: An empty chart event fails

- **WHEN** a chat turn emits a chart event whose content is empty
- **THEN** the chart feature point is fail, not pass

#### Scenario: A missing engine is not a pass

- **WHEN** no MySQL, Databricks, Snowflake, ClickHouse, Trino, Kyuubi, HeavyDB, DuckDB, or SQLite instance is available
- **THEN** that connector is not-enabled

### Requirement: Existing business catalogs stay intact

The experience MUST NOT delete the StarSea or Wutong connections, MUST NOT confirm semantic-layer reset, and MUST NOT import with replace enabled a payload whose databases include StarSea or Wutong. Reset rebuilds every database. Replace deletes semantic objects that belong to databases named in the payload and are absent from that payload.

#### Scenario: Reset is shown and not confirmed

- **WHEN** the operator opens semantic-layer reset
- **THEN** the warning is recorded and the confirm action is not taken

#### Scenario: A full-catalog payload is not replaced onto the live catalogs

- **WHEN** an export names StarSea or Wutong
- **THEN** that file is not imported with replace enabled

### Requirement: User-facing entries are used when they exist

A feature that has a page or control MUST be exercised there, not only through its API. The API MAY be used to read back what the page saved, to capture stream events, and to reach capabilities that have no page. FastAPI on its private port MUST NOT be called with a forged user identity. Client calls go through the web gateway.

#### Scenario: Terms are edited in the glossary page

- **WHEN** a term description is changed
- **THEN** the operator uses the Terms page and then reads the value back

#### Scenario: Private backend identity is not forged

- **WHEN** the experience calls an authenticated API
- **THEN** the call uses the web gateway with a session or an API token

### Requirement: Known gaps are observed again

The experience MUST repeat the operations already seen to fail or to be refused: synonym patch, semantic-edge write, cross-database SQL execution, chart content, use of a defined measure's expression, a Wutong calculation question, and a follow-up in the same conversation. The new outcome replaces silence. It does not require the product to have changed.

#### Scenario: Cross-database execution is attempted

- **WHEN** the operator asks whether a StarSea player and a Wutong member are the same person
- **THEN** the record states whether any executed SQL names both databases and whether the answer invents a join between them

### Requirement: Dormant compilation branches use a disposable database

Views, query history, term families, inferred foreign keys that are not declared, unmatched foreign-key attachment, and bridge-table SQL attributes MUST be exercised on a new PostgreSQL database created for this experience. That database MUST be the one whose connection is updated and deleted. Distinct-value scanning on and off MUST be compared there. PII detection MUST be turned on only for that database's ingest and turned off afterward. StarSea and Wutong MUST NOT be re-ingested to reach these branches.

#### Scenario: The disposable database is the only connection removed

- **WHEN** a connection is deleted
- **THEN** it is the disposable database and StarSea and Wutong remain connected

#### Scenario: Compilation inputs that the current catalogs lack are present

- **WHEN** the disposable database is compiled
- **THEN** it contains a view, query history, a prefixed pair of copied tables, two columns with overlapping values and no declared foreign key, a bridge table, and a column that PII detection can classify

### Requirement: Access paths include a viewer, a token, and MCP

The experience MUST invite a viewer, accept that invite, and observe that the viewer can chat and manage their own API token but cannot open Settings, Analytics, export, or delete a conversation. An API token MUST be used for a gateway read, MUST stop working after revocation, and MUST be refused when used to mint another token. MCP MUST be started against the web app. Its browser sign-in MUST pass consent and handoff. The nine read tools MUST be called in the documented order, and no MCP write MUST be available. The operator MUST NOT edit the user-level MCP client configuration unless they confirm that edit separately.

#### Scenario: A viewer token cannot administer the catalog

- **WHEN** a viewer's API token calls an admin-only route
- **THEN** the call is refused

#### Scenario: MCP reads and does not write

- **WHEN** the MCP session lists its tools
- **THEN** the nine read tools are present and compilation, import, and glossary writes are absent

### Requirement: Disposable import is scoped

Import MUST be attempted only with a payload whose catalog databases are the disposable database. The experience MUST run that import with replace disabled and with replace enabled, and with embed disabled and enabled, then compare a following export of that same database to the imported document. Objects that the export format omits, including certification, MUST be recorded as omitted rather than as an import failure.

#### Scenario: Replace stays inside the disposable database

- **WHEN** the disposable payload is imported with replace enabled
- **THEN** StarSea and Wutong term counts are unchanged

### Requirement: The record holds no secrets

The experience record MUST NOT contain passwords, API keys, session cookies, API tokens, or sample values that are phone numbers, email addresses, or other direct identifiers. Connection identities MAY include host, port, database name, and username.

#### Scenario: A minted token is not pasted into the record

- **WHEN** an API token is created and used
- **THEN** the record states that the call succeeded or failed and does not include the token

### Requirement: Product source stays unchanged

This experience MUST NOT modify application source, schema migrations, or the running service's environment variables. A product defect found during the experience MUST be recorded as fail or unsupported and left unfixed by this change.

#### Scenario: A failed chart does not become a code change

- **WHEN** chart content is empty
- **THEN** the outcome is recorded and the chart implementation is not edited
