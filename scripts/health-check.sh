#!/usr/bin/env bash
# ====================================================================
# scripts/health-check.sh
# ====================================================================
# Comprehensive end-to-end infrastructure and service health check.
# Tests PostgreSQL, Redis instances, Backend, Frontend, WebSocket,
# Workers, and Scheduler.
# ====================================================================

set -euo pipefail

SITE_NAME="${SITE_NAME:-erp.localhost}"
DB_HOST="${DB_HOST:-db}"
DB_PORT="${DB_PORT:-5432}"
POSTGRES_USER="${POSTGRES_USER:-postgres}"
POSTGRES_PASSWORD="${POSTGRES_PASSWORD:-}"
BACKEND_HOST="${BACKEND_HOST:-backend}"
BACKEND_PORT="${BACKEND_PORT:-8000}"
FRONTEND_HOST="${FRONTEND_HOST:-frontend}"
FRONTEND_PORT="${FRONTEND_PORT:-80}"
WEBSOCKET_HOST="${WEBSOCKET_HOST:-websocket}"
WEBSOCKET_PORT="${WEBSOCKET_PORT:-9000}"

REDIS_CACHE_HOST="${REDIS_CACHE_HOST:-redis-cache}"
REDIS_QUEUE_HOST="${REDIS_QUEUE_HOST:-redis-queue}"
REDIS_SOCKETIO_HOST="${REDIS_SOCKETIO_HOST:-redis-socketio}"

FAILED=0

echo "============================================================"
echo " Frappe + ERPNext (PostgreSQL) Infrastructure Health Check  "
echo " Date: $(date -u '+%Y-%m-%d %H:%M:%S UTC')"
echo "============================================================"

check_service() {
    local name="$1"
    local command="$2"
    echo -n "[CHECK] ${name}... "
    if eval "${command}" >/dev/null 2>&1; then
        echo "OK"
    else
        echo "FAILED"
        FAILED=$((FAILED + 1))
    fi
}

# 1. PostgreSQL Check
check_service "PostgreSQL Server Readiness (${DB_HOST}:${DB_PORT})" \
    "pg_isready -h '${DB_HOST}' -p '${DB_PORT}' -U '${POSTGRES_USER}'"

if [[ -n "${POSTGRES_PASSWORD}" ]]; then
    check_service "PostgreSQL Authentication & Query Execution" \
        "PGPASSWORD='${POSTGRES_PASSWORD}' psql -h '${DB_HOST}' -p '${DB_PORT}' -U '${POSTGRES_USER}' -d template1 -c 'SELECT 1;' "
fi

# 2. Redis Checks
check_service "Redis Cache Readiness (${REDIS_CACHE_HOST}:6379)" \
    "python3 -c \"import socket; s = socket.socket(); s.settimeout(2); s.connect(('${REDIS_CACHE_HOST}', 6379)); s.sendall(b'PING\r\n'); res = s.recv(1024); exit(0 if b'+PONG' in res else 1)\""

check_service "Redis Queue Readiness (${REDIS_QUEUE_HOST}:6379)" \
    "python3 -c \"import socket; s = socket.socket(); s.settimeout(2); s.connect(('${REDIS_QUEUE_HOST}', 6379)); s.sendall(b'PING\r\n'); res = s.recv(1024); exit(0 if b'+PONG' in res else 1)\""

check_service "Redis SocketIO Readiness (${REDIS_SOCKETIO_HOST}:6379)" \
    "python3 -c \"import socket; s = socket.socket(); s.settimeout(2); s.connect(('${REDIS_SOCKETIO_HOST}', 6379)); s.sendall(b'PING\r\n'); res = s.recv(1024); exit(0 if b'+PONG' in res else 1)\""

# 3. Backend HTTP Check
check_service "Backend Gunicorn API (http://${BACKEND_HOST}:${BACKEND_PORT}/api/method/frappe.ping)" \
    "curl -sf --max-time 5 -H 'Host: ${SITE_NAME}' 'http://${BACKEND_HOST}:${BACKEND_PORT}/api/method/frappe.ping'"

# 4. WebSocket Check
check_service "WebSocket Server (http://${WEBSOCKET_HOST}:${WEBSOCKET_PORT}/socket.io/)" \
    "curl -sf --max-time 5 'http://${WEBSOCKET_HOST}:${WEBSOCKET_PORT}/socket.io/?EIO=4&transport=polling'"

# 5. Frontend Nginx Checks
check_service "Frontend Health Endpoint (http://${FRONTEND_HOST}:${FRONTEND_PORT}/healthz)" \
    "curl -sf --max-time 5 'http://${FRONTEND_HOST}:${FRONTEND_PORT}/healthz'"

check_service "Frontend Reverse Proxy (http://${FRONTEND_HOST}:${FRONTEND_PORT}/api/method/frappe.ping)" \
    "curl -sf --max-time 5 -H 'Host: ${SITE_NAME}' 'http://${FRONTEND_HOST}:${FRONTEND_PORT}/api/method/frappe.ping'"

# 6. RQ Worker & Scheduler Verification
check_service "Background Workers (RQ active workers >= 1)" \
    "python3 -c \"import frappe; from rq import Worker; from frappe.utils.background_jobs import get_redis_conn; frappe.init(site='${SITE_NAME}'); conn = get_redis_conn(); workers = Worker.all(connection=conn); exit(0 if len(workers) >= 1 else 1)\""

check_service "Scheduler Service (Enabled and Running)" \
    "python3 -c \"import frappe; from frappe.utils import scheduler; frappe.init(site='${SITE_NAME}'); frappe.connect(); exit(0 if not scheduler.is_scheduler_disabled() else 1)\""

echo "============================================================"
if [[ ${FAILED} -eq 0 ]]; then
    echo " ALL HEALTH CHECKS PASSED SUCCESSFULLY (0 failures)!"
    exit 0
else
    echo " HEALTH CHECK FINISHED WITH ${FAILED} FAILURE(S)."
    exit 1
fi
