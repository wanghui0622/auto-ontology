#!/bin/bash
# Runs once on first Postgres data directory initialization.
set -euo pipefail

echo "[wutong] applying DDL..."
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" \
  -f /sql/01_create_schemas.sql
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" \
  -f /sql/02_create_tables.sql
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" \
  -f /sql/03_constraints_indexes.sql

READONLY_USER="${WUTONG_READONLY_USER:-wutong_readonly}"
READONLY_PASSWORD="${WUTONG_READONLY_PASSWORD:-wutong_readonly_password}"

echo "[wutong] creating readonly role ${READONLY_USER}..."
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<SQL
DO \$\$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = '${READONLY_USER}') THEN
    CREATE ROLE ${READONLY_USER} LOGIN PASSWORD '${READONLY_PASSWORD}';
  END IF;
END
\$\$;

GRANT CONNECT ON DATABASE ${POSTGRES_DB} TO ${READONLY_USER};
SQL

psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" \
  -v readonly_user="${READONLY_USER}" \
  -f /sql/04_grants_readonly.sql

echo "[wutong] schema bootstrap complete."
