#!/usr/bin/env bash
# ====================================================================
# scripts/backup.sh
# ====================================================================
# Automated PostgreSQL database and uploaded files backup script.
# Produces timestamped compressed database dumps and file archives.
# Implements retention policy (retains last N days).
# ====================================================================

set -euo pipefail

SITE_NAME="${SITE_NAME:-erp.localhost}"
DB_HOST="${DB_HOST:-db}"
DB_PORT="${DB_PORT:-5432}"
POSTGRES_USER="${POSTGRES_USER:-postgres}"
POSTGRES_PASSWORD="${POSTGRES_PASSWORD:?POSTGRES_PASSWORD must be set}"
BACKUP_DIR="${BACKUP_DIR:-/home/frappe/frappe-bench/backups}"
RETENTION_DAYS="${RETENTION_DAYS:-14}"

TIMESTAMP="$(date +%Y%m%d_%H%M%S)"
BENCH_DIR="/home/frappe/frappe-bench"
SITE_DIR="${BENCH_DIR}/sites/${SITE_NAME}"
SITE_CONFIG="${SITE_DIR}/site_config.json"

mkdir -p "${BACKUP_DIR}"

echo "============================================================"
echo " Initiating Backup: ${SITE_NAME} (${TIMESTAMP})             "
echo "============================================================"

if [[ ! -f "${SITE_CONFIG}" ]]; then
    echo "ERROR: Site config for '${SITE_NAME}' not found at ${SITE_CONFIG}."
    exit 1
fi

# Extract DB name from site_config.json
DB_NAME=$(python3 -c "import json; print(json.load(open('${SITE_CONFIG}')).get('db_name', ''))")

if [[ -z "${DB_NAME}" ]]; then
    echo "ERROR: Could not determine db_name from ${SITE_CONFIG}."
    exit 1
fi

echo "==> Target PostgreSQL Database: ${DB_NAME}"
DB_DUMP_FILE="${BACKUP_DIR}/${SITE_NAME}_database_${TIMESTAMP}.sql.gz"

echo "==> Dumping PostgreSQL database using pg_dump..."
export PGPASSWORD="${POSTGRES_PASSWORD}"
pg_dump -h "${DB_HOST}" -p "${DB_PORT}" -U "${POSTGRES_USER}" -d "${DB_NAME}" \
    --clean --if-exists --no-owner --no-privileges | gzip -9 > "${DB_DUMP_FILE}"
unset PGPASSWORD

echo "==> Database dump saved: ${DB_DUMP_FILE} ($(du -h "${DB_DUMP_FILE}" | cut -f1))"

# Backup Site Files (public and private files)
FILES_TAR_FILE="${BACKUP_DIR}/${SITE_NAME}_files_${TIMESTAMP}.tar.gz"
echo "==> Archiving uploaded site files..."
tar -czf "${FILES_TAR_FILE}" -C "${SITE_DIR}" \
    $(test -d "${SITE_DIR}/public" && echo "public") \
    $(test -d "${SITE_DIR}/private" && echo "private") \
    site_config.json

echo "==> Files archive saved: ${FILES_TAR_FILE} ($(du -h "${FILES_TAR_FILE}" | cut -f1))"

# Retention cleanup
echo "==> Cleaning up backups older than ${RETENTION_DAYS} days..."
find "${BACKUP_DIR}" -name "${SITE_NAME}_*" -mtime "+${RETENTION_DAYS}" -exec rm -f {} \; || true

echo "============================================================"
echo " Backup Completed Successfully for ${SITE_NAME}!"
echo "============================================================"

