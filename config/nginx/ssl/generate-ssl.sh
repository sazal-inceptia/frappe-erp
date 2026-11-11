#!/usr/bin/env bash
# ====================================================================
# SSL Certificate Generation Script
# Generates a self-signed TLS/SSL certificate for local development
# or testing environments, and sets up folder structure for Certbot/Let's Encrypt.
# ====================================================================

set -euo pipefail

SSL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LIVE_DIR="${SSL_DIR}/live"
DOMAIN="${1:-erp.localhost}"

echo "==> Setting up SSL directories at ${LIVE_DIR}..."
mkdir -p "${LIVE_DIR}"

if [[ -f "${LIVE_DIR}/privkey.pem" && -f "${LIVE_DIR}/fullchain.pem" ]]; then
    echo "==> SSL certificates already exist in ${LIVE_DIR}. Skipping generation."
    exit 0
fi

echo "==> Generating self-signed certificate for ${DOMAIN} (valid 365 days)..."
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
    -keyout "${LIVE_DIR}/privkey.pem" \
    -out "${LIVE_DIR}/fullchain.pem" \
    -subj "/C=US/ST=State/L=City/O=FrappeERP/OU=IT/CN=${DOMAIN}"

chmod 600 "${LIVE_DIR}/privkey.pem"
chmod 644 "${LIVE_DIR}/fullchain.pem"

echo "==> Certificate successfully generated at:"
echo "    - Private Key: ${LIVE_DIR}/privkey.pem"
echo "    - Public Cert: ${LIVE_DIR}/fullchain.pem"

