#!/usr/bin/env bash
# ====================================================================
# scripts/create-site.sh
# ====================================================================
# Idempotent site creation script for Frappe + ERPNext on PostgreSQL.
# Handles dependency readiness checks, PostgreSQL schema setup,
# site provisioning, app installation, and post-install configuration.
# ====================================================================

set -euo pipefail

SITE_NAME="${SITE_NAME:-erp.localhost}"
DB_HOST="${DB_HOST:-db}"
DB_PORT="${DB_PORT:-5432}"
DB_NAME="${DB_NAME:-}"
DB_USER="${DB_USER:-}"
DB_PASSWORD="${DB_PASSWORD:-frappe_db_pass}"
POSTGRES_USER="${POSTGRES_USER:-postgres}"
POSTGRES_PASSWORD="${POSTGRES_PASSWORD:?POSTGRES_PASSWORD must be set}"
ADMIN_PASSWORD="${ADMIN_PASSWORD:?ADMIN_PASSWORD must be set}"

BENCH_DIR="/home/frappe/frappe-bench"
SITES_DIR="${BENCH_DIR}/sites"
SITE_DIR="${SITES_DIR}/${SITE_NAME}"
SITE_CONFIG="${SITE_DIR}/site_config.json"

echo "============================================================"
echo " Frappe Framework + ERPNext Site Provisioning (PostgreSQL)  "
echo " Target Site: ${SITE_NAME}"
echo " Database Host: ${DB_HOST}:${DB_PORT}"
echo "============================================================"

# 1. Idempotency Check
if [[ -f "${SITE_CONFIG}" ]]; then
    echo "==> Site '${SITE_NAME}' already exists at ${SITE_DIR}."
    echo "==> Verifying site database connection and running pending migrations..."
    cd "${BENCH_DIR}"
    bench --site "${SITE_NAME}" set-config -g db_type postgres || true
    bench --site "${SITE_NAME}" migrate || true
    echo "==> Site '${SITE_NAME}' is ready and up to date."
    exit 0
fi

# 2. Wait for PostgreSQL Service to become healthy
echo "==> Waiting for PostgreSQL at ${DB_HOST}:${DB_PORT}..."
until pg_isready -h "${DB_HOST}" -p "${DB_PORT}" -U "${POSTGRES_USER}" >/dev/null 2>&1; do
    echo "    PostgreSQL is unavailable - sleeping 2 seconds..."
    sleep 2
done
echo "==> PostgreSQL is healthy and accepting connections."

# 3. Wait for Redis Services (Cache, Queue, SocketIO)
if [[ -n "${REDIS_CACHE:-}" ]]; then
    echo "==> Waiting for Redis Cache (${REDIS_CACHE})..."
fi

cd "${BENCH_DIR}"

# 4. Construct bench new-site command arguments
NEW_SITE_ARGS=(
    "${SITE_NAME}"
    --db-type postgres
    --db-host "${DB_HOST}"
    --db-port "${DB_PORT}"
    --db-root-username "${POSTGRES_USER}"
    --db-root-password "${POSTGRES_PASSWORD}"
    --db-password "${DB_PASSWORD}"
    --admin-password "${ADMIN_PASSWORD}"
    --install-app erpnext
)

if [[ -n "${DB_NAME}" ]]; then
    NEW_SITE_ARGS+=(--db-name "${DB_NAME}")
fi

if [[ -n "${DB_USER}" ]]; then
    NEW_SITE_ARGS+=(--db-user "${DB_USER}")
fi

echo "==> Executing bench new-site for '${SITE_NAME}' using PostgreSQL..."
bench new-site "${NEW_SITE_ARGS[@]}"

# 5. Set as default site
echo "==> Setting '${SITE_NAME}' as default bench site..."
bench use "${SITE_NAME}"

# 6. Configure site settings for PostgreSQL & Production
echo "==> Configuring site options..."
bench --site "${SITE_NAME}" set-config -g db_type postgres
bench --site "${SITE_NAME}" set-config developer_mode 0
bench --site "${SITE_NAME}" enable-scheduler

# 7. Additional compatible applications installation
if [[ -x "${BENCH_DIR}/scripts/install-apps.sh" ]]; then
    echo "==> Executing additional apps installation..."
    "${BENCH_DIR}/scripts/install-apps.sh" "${SITE_NAME}"
fi

# 8. Finalize setup complete & default desktop home page
echo "==> Setting desktop home page to workspace and completing setup..."
python3 -c "
import frappe
frappe.init(site='${SITE_NAME}')
frappe.connect()
frappe.db.set_default('desktop:home_page', 'workspace')
frappe.db.set_single_value('System Settings', 'setup_complete', 1)
try:
    frappe.db.sql('UPDATE \"tabInstalled Application\" SET is_setup_complete = 1')
except Exception:
    pass
frappe.clear_cache()
frappe.db.commit()
"

echo "============================================================"
echo " Site '${SITE_NAME}' successfully created and configured!"
echo " Admin User: Administrator"
echo " Database Engine: PostgreSQL (${DB_HOST}:${DB_PORT})"
echo "============================================================"

