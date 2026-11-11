#!/usr/bin/env bash
# ====================================================================
# scripts/install.sh
# ====================================================================
# Main entrypoint script to deploy, initialize, and verify the
# complete Dockerized Frappe + ERPNext stack on PostgreSQL.
# ====================================================================

set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${PROJECT_DIR}"

echo "============================================================"
echo " Frappe Framework + ERPNext (PostgreSQL Engine) Deployment  "
echo " Working Directory: ${PROJECT_DIR}"
echo "============================================================"

# 1. Check Prerequisites
echo "==> Checking local prerequisites..."
command -v docker >/dev/null 2>&1 || { echo "ERROR: docker is required but not installed."; exit 1; }
docker compose version >/dev/null 2>&1 || { echo "ERROR: docker compose is required but not installed."; exit 1; }

# 2. Environment Configuration
if [[ ! -f ".env" ]]; then
    echo "==> Creating .env from .env.example..."
    cp .env.example .env
    # Generate unique secure passwords
    DB_PASS="$(openssl rand -hex 16)"
    PG_PASS="$(openssl rand -hex 16)"
    ADMIN_PASS="$(openssl rand -hex 12)"
    
    # Replace placeholder passwords in .env
    sed -i.bak "s/CHANGE_ME_DB_PASSWORD/${DB_PASS}/g" .env
    sed -i.bak "s/CHANGE_ME_POSTGRES_PASSWORD/${PG_PASS}/g" .env
    sed -i.bak "s/CHANGE_ME_ADMIN_PASSWORD/${ADMIN_PASS}/g" .env
    rm -f .env.bak
    echo "==> Generated unique credentials in .env"
fi

# Source .env
set -a
source .env
set +a

# 3. SSL Certificate Setup
echo "==> Initializing SSL certificate..."
chmod +x config/nginx/ssl/generate-ssl.sh
./config/nginx/ssl/generate-ssl.sh "${SITE_NAME}"

# 4. Create persistent volume host mount directories if needed
mkdir -p backups logs sites

# 5. Build custom image or start services
echo "==> Launching Docker Compose stack..."
docker compose up -d --remove-orphans

echo "==> Waiting for site-init container to complete site provisioning..."
docker compose logs -f site-init

echo "==> Checking stack service status..."
docker compose ps

echo "==> Running infrastructure health checks..."
chmod +x scripts/*.sh scripts/*.py
docker compose exec backend bash /home/frappe/frappe-bench/scripts/health-check.sh || {
    echo "WARNING: Health checks reported warnings. Check container logs with 'docker compose logs'."
}

echo "============================================================"
echo " Frappe ERP Environment is now running!"
echo " Web URL:      http://${SITE_NAME}:${FRONTEND_PORT:-8080}"
echo " HTTPS URL:    https://${SITE_NAME}:${FRONTEND_SSL_PORT:-8443}"
echo " User:         Administrator"
echo " Password:     ${ADMIN_PASSWORD}"
echo " Database:     PostgreSQL (${DB_HOST:-db}:5432)"
echo "============================================================"

