-- 只读账号。REFERENCES 让 information_schema 能看到主键，同时不允许改数据。
-- psql -v readonly_user=wutong_readonly -f sql/04_grants_readonly.sql

GRANT USAGE ON SCHEMA org, member, catalog, trade, supply, channel TO :"readonly_user";

GRANT SELECT ON ALL TABLES IN SCHEMA org TO :"readonly_user";
GRANT SELECT ON ALL TABLES IN SCHEMA member TO :"readonly_user";
GRANT SELECT ON ALL TABLES IN SCHEMA catalog TO :"readonly_user";
GRANT SELECT ON ALL TABLES IN SCHEMA trade TO :"readonly_user";
GRANT SELECT ON ALL TABLES IN SCHEMA supply TO :"readonly_user";
GRANT SELECT ON ALL TABLES IN SCHEMA channel TO :"readonly_user";

GRANT REFERENCES ON ALL TABLES IN SCHEMA org TO :"readonly_user";
GRANT REFERENCES ON ALL TABLES IN SCHEMA member TO :"readonly_user";
GRANT REFERENCES ON ALL TABLES IN SCHEMA catalog TO :"readonly_user";
GRANT REFERENCES ON ALL TABLES IN SCHEMA trade TO :"readonly_user";
GRANT REFERENCES ON ALL TABLES IN SCHEMA supply TO :"readonly_user";
GRANT REFERENCES ON ALL TABLES IN SCHEMA channel TO :"readonly_user";
