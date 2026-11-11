#!/usr/bin/env bash
# ====================================================================
# scripts/restore.sh
# ====================================================================
# Database and files restore script for Frappe + ERPNext on PostgreSQL.
# Restores a compressed SQL dump into PostgreSQL and unpacks files.
# ====================================================================

set -euo pipefail

SITE_NAME="${SITE_NAME:-erp.localhost}"
DB_HOST="${DB_HOST:-db}"
DB_PORT="${DB_PORT:-5432}"
POSTGRES_USER="${POSTGRES_USER:-postgres}"
POSTGRES_PASSWORD="${POSTGRES_PASSWORD:-}"

BENCH_DIR="/home/frappe/frappe-bench"
SITE_DIR="${BENCH_DIR}/sites/${SITE_NAME}"
SITE_CONFIG="${SITE_DIR}/site_config.json"

if [[ $# -lt 1 ]]; then
    echo "Usage: $0 <path-to-database-dump.sql.gz> [path-to-files-archive.tar.gz]"
    exit 1
fi

DB_DUMP="$1"
FILES_ARCHIVE="${2:-}"

if [[ ! -f "${DB_DUMP}" ]]; then
    echo "ERROR: Database dump file '${DB_DUMP}' not found."
    exit 1
fi

if [[ ! -f "${SITE_CONFIG}" ]]; then
    echo "ERROR: Site config for '${SITE_NAME}' not found at ${SITE_CONFIG}."
    exit 1
fi

DB_NAME=$(python3 -c "import json; conf=json.load(open('${SITE_CONFIG}')); print(conf.get('db_name', ''))")
DB_USER=$(python3 -c "import json; conf=json.load(open('${SITE_CONFIG}')); print(conf.get('db_user') or conf.get('db_name', ''))")
DB_PASS=$(python3 -c "import json; conf=json.load(open('${SITE_CONFIG}')); print(conf.get('db_password', ''))")

echo "============================================================"
echo " Restoring Database for Site: ${SITE_NAME}"
echo " Database: ${DB_NAME} on ${DB_HOST}:${DB_PORT} as ${DB_USER}"
echo " Dump File: ${DB_DUMP}"
echo "============================================================"

# Restore directly as the site database owner so all tables retain correct ownership
export PGPASSWORD="${DB_PASS}"

echo "==> Restoring database dump into ${DB_NAME}..."
if [[ "${DB_DUMP}" == *.gz ]]; then
    gzip -dc "${DB_DUMP}" | psql -h "${DB_HOST}" -p "${DB_PORT}" -U "${DB_USER}" -d "${DB_NAME}"
else
    psql -h "${DB_HOST}" -p "${DB_PORT}" -U "${DB_USER}" -d "${DB_NAME}" < "${DB_DUMP}"
fi

unset PGPASSWORD

if [[ -n "${FILES_ARCHIVE}" && -f "${FILES_ARCHIVE}" ]]; then
    echo "==> Extracting files archive into ${SITE_DIR}..."
    tar -xzf "${FILES_ARCHIVE}" -C "${SITE_DIR}"
fi

echo "==> Running bench migrate..."
cd "${BENCH_DIR}"
bench --site "${SITE_NAME}" migrate

echo "============================================================"
echo " Restore Completed Successfully for ${SITE_NAME}!"
echo "============================================================"
