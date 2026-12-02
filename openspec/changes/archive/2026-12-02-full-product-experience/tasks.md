# Tasks

## 1. Ledger and baseline

- [x] 1.1 Create `docs/auto-ontology-evaluation/11-full-product-experience.md` with a ledger table whose outcome column only allows pass, fail, unsupported, or not-enabled, and verify the file exists and contains no secrets
- [x] 1.2 Record the running ports, version, and that calls go through `localhost:3000`, and verify backend `:3101` is not called with a forged user header
- [x] 1.3 Count StarSea and Wutong terms before any import and write both numbers in the ledger, and verify the two numbers are present before later import tasks

## 2. Runtime and sign-in

- [x] 2.1 Call web health, backend health, backend liveness, ingestion health, and ingestion liveness, and verify each status is recorded
- [x] 2.2 Sign in with the admin email and password, confirm the login page has no self-service sign-up, sign out, and sign in again, and verify the ledger has all three outcomes
- [x] 2.3 Open pgAdmin on port 5050 if it is listening, otherwise record not-enabled, and verify the ledger says which

## 3. Existing catalog

- [x] 3.1 Browse both databases down to a column in `/data`, including primary keys and foreign keys, and verify the ledger names one table from each database
- [x] 3.2 Open one column with samples, one with distinct values, one with a format, and one marked unique, and verify each is recorded
- [x] 3.3 Record that current tables are base tables and that stored query history is empty, and verify view and query-history outcomes point at the disposable database rather than being left blank
- [x] 3.4 Edit and read back a database, schema, table, and column description, and verify all four read backs match
- [x] 3.5 On Connections, list both PostgreSQL connections, run test, and record the engine list, the `CONNECTION_STRINGS` source flag, and Vault as not configured, and verify no business connection was created or deleted

## 4. Glossary, exploration, and discovery

- [x] 4.1 Search Terms, open a detail, edit a description, rename a non-critical term and rename it back, and verify the read-back matches
- [x] 4.2 Certify a description only, then certify the name as well, and verify the partial state and the full state are both recorded
- [x] 4.3 Edit a column attribute's name, description, certification, and sample text, read it back, and record whether its embedding text changed, and verify the ledger has both the read-back and the embedding outcome
- [x] 4.4 Attempt to save synonyms only, and verify the outcome is the observed refusal rather than a blank
- [x] 4.5 Open the table graph and the semantic graph, filter by database, zoom, and hover a node, and verify both graphs have node and edge counts in the ledger
- [x] 4.6 Open an in-database term path and the player-to-member path, plus table, column, column-attribute, SQL-attribute, stored-query, and node-relationship details, and verify the cross-database path outcome is explicit
- [x] 4.7 Attempt to edit a semantic edge, including the missing campaign-reward edge, and verify the outcome is unsupported with the observed response
- [x] 4.8 Search in Discovery with object, description, synonym, tag, database, and untagged filters, and verify tab counts match the unfiltered total for that query
- [x] 4.9 Leave "save a rule from a search hit" unchecked until a tag and a rule exist, and verify task 8.8 closes it

## 5. Measures, analyses, and chat

- [x] 5.1 Validate a full `SELECT` measure, create it, patch only its description, replace its expression, request a description suggestion, certify it, and verify SQL is unchanged by the metadata patch
- [x] 5.2 Delete that new measure and verify it is gone, while the pre-existing successful-recharge measure remains
- [x] 5.3 Create, validate, edit, and delete a SQL analysis, open `/analysis?focus=<id>` before deleting, and verify an unknown table is rejected and a duplicate name conflicts
- [x] 5.4 Create, edit, and delete a PQL analysis, open `/analysis?focus=<id>&mode=pql`, and verify both the page and the deep link were used
- [x] 5.5 Ask in chat for the defined recharge measure and for the saved SQL analysis by name, and verify the ledger says whether the expression and `custom_analyses_used` were actually used
- [x] 5.6 Create, rename, and delete a conversation, open `/chat?focus=<id>`, and record whether "Semantic Layer Not Ready" is shown, and verify the empty state was not forced by reset
- [x] 5.7 Send one request without `conversation_id` and one multi-turn thread, wait for `[DONE]`, and verify the one-shot has no chart step and the follow-up is recorded
- [x] 5.8 Send an overlapping turn, cancel a running turn, and refresh a running conversation, and verify 409, cancel, and resume are each recorded
- [x] 5.9 Capture step, sql, result, charts, error, and `[DONE]` from one stream, and verify each event type is marked seen or absent
- [x] 5.10 Ask an information question, one StarSea calculation, one Wutong calculation, and an ambiguous "how many orders" question, and verify each outcome includes whether SQL ran
- [x] 5.11 Ask a cross-database identity question, and verify the ledger says whether executed SQL names both databases and whether a join was invented
- [x] 5.12 Call entity-coverage for one question, and verify the score is recorded and that chat itself did not need that call
- [x] 5.13 Inside a conversation, request bar, horizontal bar, line, area, grouped bar, delta, KPI, and line carousel, export one chart CSV, and verify each type is pass or fail rather than omitted
- [x] 5.14 Turn visualization off for one question and restore it, and verify the ledger shows the off result and that the switch is back on
- [x] 5.15 Lower the SQL timeout, run one slow query, then restore 30 seconds, and verify the restored value is recorded
- [x] 5.16 Add a custom prompt and an acronym, ask one question that depends on each, then delete both, and verify Settings → Semantic Input no longer lists them
- [x] 5.17 Record the grep tool as not turned on, and verify the ledger outcome is not-enabled rather than pass

## 6. Compilation controls and export backup

- [x] 6.1 Read compilation status and history, including the 24-hour schedule as reported there, and verify last success or failure is recorded without starting a reset
- [x] 6.2 Toggle semantic compilation off and back on, and verify existing StarSea and Wutong terms are still present after it returns to idle
- [x] 6.3 Export native YAML for all databases and for one database, export Ossie, and verify the files exist outside the ledger and that certification and synonym omissions are recorded
- [x] 6.4 Keep the all-database export as a backup and do not import it, and verify the ledger says it was not imported

## 7. People, groups, zones, tags, and rules

- [x] 7.1 Invite a viewer, accept `/invite/<token>` in a separate session, edit that user, send a password reset, and verify the viewer can sign in
- [x] 7.2 As the viewer, confirm Settings and Analytics are absent, chat works, conversation delete is refused, and the viewer's own API token can be created, and verify each outcome is recorded
- [x] 7.3 Create a group, set its color, members, and role, assign it as owner of one term, edit that term as the viewer, then delete the group, and verify the viewer edit succeeded because of ownership
- [x] 7.4 Create, edit, change status, and delete a zone, and verify the exploration zone marker API agrees before deletion
- [x] 7.5 Create a tag, rename it, attach it to a table or column, detach it, and delete it, and verify the tag detail lists the target while it is attached
- [x] 7.6 Create a rule, rename it, and delete it, and verify a rule replay is recorded on the next disposable ingest or compile rather than invented on StarSea
- [x] 7.7 Open SSO settings and record the callback path, and verify SSO login and connection-level SSO federation are not-enabled when no identity provider is configured
- [x] 7.8 Return to Discovery, filter by the tag and by untagged, save a rule from a hit, and verify task 4.9 is satisfied before those objects are deleted

## 8. Disposable database

- [x] 8.1 Create a new PostgreSQL containing a view, `OLD_ROOMS` and `NEW_ROOMS`, overlapping values without a declared foreign key, a bridge table, a query-history source the connector can read, and an email or phone column, and verify those objects exist in the source database
- [x] 8.2 Test the connection, create it with a schema allowlist and allow and deny regexes, update it, and verify deny wins and StarSea and Wutong are untouched
- [x] 8.3 Ingest and compile that database, and verify the catalog shows the view, any captured query history, a term family, an inferred semantic edge, a default join, attachment of an unmatched foreign-key column, and any bridge SQL attribute
- [x] 8.4 If query history cannot be captured, record not-enabled and name the connector's history source, and verify no history rows were inserted by hand
- [x] 8.5 Compare distinct-value scanning on and off for a new table in this database, and verify both outcomes are recorded
- [x] 8.6 Run one more compile and record whether the chosen default join stuck, and verify the outcome is recorded even if the choice was recomputed
- [x] 8.7 Turn PII detection on, ingest the disposable database, record that samples may leave the machine without quoting them, turn PII off, and verify the switch reads off

## 9. Scoped import

- [x] 9.1 Export only the disposable database and check the YAML names no StarSea or Wutong database, and verify the check is written in the ledger before import
- [x] 9.2 Import that payload with replace off and embed off, then with replace on and embed on, and verify StarSea and Wutong term counts still match task 1.3
- [x] 9.3 Export the disposable database again and compare term, edge, and measure counts, and verify omitted certification is recorded as an export gap rather than an import failure

## 10. Tokens, MCP, and analytics

- [x] 10.1 Mint an admin token, call `GET /api/terms` through the gateway, revoke it, and verify the revoked call returns 401 and the token text is not in the ledger
- [x] 10.2 With the viewer token, call an admin-only route and attempt to mint another token, and verify both are refused
- [x] 10.3 Start MCP against `http://localhost:3000` without editing user-level MCP client config, sign in through consent and handoff, and verify port 3003 accepts the session
- [x] 10.4 Call `check_readiness`, `search_terms`, `get_term`, `get_term_columns`, `get_term_sql_attributes`, `get_sql_attribute`, `describe_table`, `check_answerable`, and `ask_question` in that order, and verify answer, SQL, rows, and reasoning are recorded for the question
- [x] 10.5 Confirm the MCP tool list has no compilation, import, or glossary write, and verify that absence is the outcome
- [x] 10.6 Open Analytics as admin, confirm the new questions appear, export CSV, and verify the viewer still cannot open the page
- [x] 10.7 Record Kumo as not-enabled unless it is already configured, and verify no business or disposable table was uploaded by this pass

## 11. Cleanup and completeness

- [x] 11.1 Delete the disposable connection, the viewer, leftover tokens, the temporary zone, tag, and rule, and verify StarSea and Wutong connections remain
- [x] 11.2 Open semantic-layer reset, record the warning, and do not confirm, and verify compilation status still shows the previous success
- [x] 11.3 Record Helm, Compose reinstall, `CONNECTION_STRINGS` precedence, Vault, the non-PostgreSQL connectors, and CLI `--help` side effects from prior observation without starting a second service, and verify each is not-enabled or explicitly tied to the earlier evidence
- [x] 11.4 Read the ledger against the coverage set in `specs/product-experience/spec.md`, and verify every feature point has exactly one allowed outcome and the file still contains no secrets
