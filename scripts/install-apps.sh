#!/usr/bin/env bash
# ====================================================================
# scripts/install-apps.sh
# ====================================================================
# Installs compatible official and core Frappe applications onto the site.
# Enforces dependency ordering: payments -> erpnext -> hrms -> webshop
# ====================================================================

set -euo pipefail

SITE_NAME="${1:-${SITE_NAME:-erp.localhost}}"
BENCH_DIR="/home/frappe/frappe-bench"

cd "${BENCH_DIR}"

echo "============================================================"
echo " Installing Applications onto Site: ${SITE_NAME}"
echo "============================================================"

# List of apps to check and install in correct dependency order
APPS_ORDER=("payments" "erpnext" "hrms" "lending" "print_designer" "telephony" "helpdesk" "insights" "vat_compliance" "webshop" "inceptia_erp")

# Get list of already installed apps on the site
INSTALLED_APPS=$(bench --site "${SITE_NAME}" list-apps 2>/dev/null || echo "")

for APP in "${APPS_ORDER[@]}"; do
    if [[ -d "${BENCH_DIR}/apps/${APP}" ]]; then
        # Ensure python editable install is present
        ${BENCH_DIR}/env/bin/pip install -e "${BENCH_DIR}/apps/${APP}" --no-deps >/dev/null 2>&1 || true
        # Ensure app is registered in sites/apps.txt (handle missing trailing newline)
        if ! grep -qx "${APP}" "${BENCH_DIR}/sites/apps.txt" 2>/dev/null; then
            if [[ -s "${BENCH_DIR}/sites/apps.txt" ]] && [[ -n "$(tail -c 1 "${BENCH_DIR}/sites/apps.txt")" ]]; then
                echo "" >> "${BENCH_DIR}/sites/apps.txt"
            fi
            echo "${APP}" >> "${BENCH_DIR}/sites/apps.txt"
        fi
        # Apply postgres patches
        if [[ -f "${BENCH_DIR}/scripts/apply-postgres-patches.py" ]]; then
            python3 "${BENCH_DIR}/scripts/apply-postgres-patches.py" >/dev/null 2>&1 || true
        fi
        if echo "${INSTALLED_APPS}" | grep -qw "${APP}"; then
            echo "--> App '${APP}' is already installed on '${SITE_NAME}'. Skipping."
        else
            echo "==> Installing app '${APP}' on site '${SITE_NAME}'..."
            bench --site "${SITE_NAME}" install-app "${APP}" || {
                echo "WARNING: Installation of '${APP}' reported warnings or issues."
            }
        fi
    else
        echo "--> App '${APP}' is not present in bench apps directory. Skipping."
    fi
done

echo "==> Running bench migrate to ensure schema consistency..."
bench --site "${SITE_NAME}" migrate

echo "============================================================"
echo " Applications check & installation completed for ${SITE_NAME}"
echo "============================================================"

