#!/usr/bin/env bash
set -e

# Link fresh assets to shared volume if running web, frontend, or configurator
if [[ -d "/home/frappe/frappe-bench/apps/frappe" && -d "/home/frappe/frappe-bench/sites" ]]; then
    # Ensure assets directory exists in sites
    mkdir -p /home/frappe/frappe-bench/sites/assets
    if [[ ! -d "/home/frappe/frappe-bench/sites/assets/frappe" && -d "/home/frappe/frappe-bench/apps/frappe/frappe/public" ]]; then
        echo "--> Populating assets from installed apps..."
        cp -rn /home/frappe/frappe-bench/apps/frappe/frappe/public /home/frappe/frappe-bench/sites/assets/frappe 2>/dev/null || true
    fi
    if [[ ! -d "/home/frappe/frappe-bench/sites/assets/erpnext" && -d "/home/frappe/frappe-bench/apps/erpnext/erpnext/public" ]]; then
        cp -rn /home/frappe/frappe-bench/apps/erpnext/erpnext/public /home/frappe/frappe-bench/sites/assets/erpnext 2>/dev/null || true
    fi
    if [[ ! -d "/home/frappe/frappe-bench/sites/assets/hrms" && -d "/home/frappe/frappe-bench/apps/hrms/hrms/public" ]]; then
        cp -rn /home/frappe/frappe-bench/apps/hrms/hrms/public /home/frappe/frappe-bench/sites/assets/hrms 2>/dev/null || true
    fi
fi

# Register mounted apps (e.g., hrms) on the bench Python path if not installed in venv
if [[ -d "/home/frappe/frappe-bench/apps" ]]; then
    for sp in /home/frappe/frappe-bench/env/lib/python*/site-packages; do
        if [[ -d "${sp}" && -w "${sp}" ]]; then
            : > "${sp}/local_apps.pth"
            for app_dir in /home/frappe/frappe-bench/apps/*; do
                app_name="$(basename "${app_dir}")"
                if [[ -d "${app_dir}/${app_name}" && ! -d "${sp}/${app_name}" ]]; then
                    echo "${app_dir}" >> "${sp}/local_apps.pth"
                fi
            done
        fi
    done
fi

exec "$@"

