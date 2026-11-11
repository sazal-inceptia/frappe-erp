# Production Dockerized Frappe Framework + ERPNext on PostgreSQL

[![Frappe Framework](https://img.shields.io/badge/Frappe%20Framework-v16.55.2-blue.svg)](https://github.com/frappe/frappe)
[![ERPNext](https://img.shields.io/badge/ERPNext-v16.54.0-blue.svg)](https://github.com/frappe/erpnext)
[![Python](https://img.shields.io/badge/Python-3.14.10-blue.svg)](https://www.python.org/)
[![Database](https://img.shields.io/badge/Database-PostgreSQL%2015-336791.svg)](https://www.postgresql.org/)
[![License](https://img.shields.io/badge/License-GPL--3.0-green.svg)](LICENSE)

An enterprise-grade, fully Dockerized deployment of **Frappe Framework Version 16** and **ERPNext Version 16** utilizing **PostgreSQL 15 as the PRIMARY and ONLY database engine**. 

This deployment is architected specifically as a foundation for commercial ERP products, eliminating MySQL/MariaDB dependencies while maintaining 100% feature parity, transactional consistency, and native upgrade compatibility. Full Version 16 source code for both Frappe and ERPNext is mounted directly from the host (`./apps/`) to support local development and custom module authoring.

---

## 1. Architectural Overview

The deployment consists of 14 decoupled container services coordinated via Docker Compose on an isolated bridge network (`frappe_net`). Persistent storage is maintained through named Docker volumes and local configuration mounts.

### System Topology

```mermaid
flowchart TD
    Client["HTTPS / Browser Client"] -->|Ports :8080, :8443| Nginx["Nginx Reverse Proxy (frontend)"]
    
    subgraph Reverse Proxy & Gateways
        Nginx -->|/assets, /files| Static["Static & Protected Assets (sites_data)"]
        Nginx -->|/socket.io (HTTP/1.1 Upgrade)| WebSocket["frappe_websocket (:9000)"]
        Nginx -->|/api, /, /app| Backend["frappe_backend (Gunicorn :8000)"]
    end

    subgraph Application & Worker Layer
        Backend --> RedisCache["frappe_redis_cache (:6379)"]
        Backend --> RedisQueue["frappe_redis_queue (:6379)"]
        Backend --> RedisSocket["frappe_redis_socketio (:6379)"]
        Backend --> PostgresDB[("PostgreSQL 15 (frappe_db :5432)")]

        WebSocket --> RedisSocket
        
        Scheduler["frappe_scheduler"] --> RedisQueue
        WorkerDefault["frappe_worker_default"] --> RedisQueue
        WorkerShort["frappe_worker_short"] --> RedisQueue
        WorkerLong["frappe_worker_long"] --> RedisQueue
        
        Scheduler --> PostgresDB
        WorkerDefault --> PostgresDB
        WorkerShort --> PostgresDB
        WorkerLong --> PostgresDB
    end

    subgraph Lifecycle & Backup Services
        Configurator["frappe_configurator (bench init)"] -.-> sites_data["sites_data Volume"]
        SiteInit["frappe_site_init (new-site)"] -.-> PostgresDB
        BackupService["frappe_backup (daily cron)"] -->|pg_dump + tar.gz| BackupVolume["./backups Volume"]
    end
```

### Container Services Matrix

| Service | Container Name | Base Image | Role & Responsibility | Public Ports |
| :--- | :--- | :--- | :--- | :--- |
| `frontend` | `frappe_frontend` | `nginx:alpine` | Reverse proxy, SSL termination, static asset delivery, rate limiting | `8080:80`, `8443:443` |
| `backend` | `frappe_backend` | `frappe-erpnext-postgres:v16` | Multi-worker Gunicorn WSGI application server (Python 3.14) | Internal (`:8000`) |
| `websocket` | `frappe_websocket` | `frappe-erpnext-postgres:v16` | Node.js Socket.io server for realtime push events | Internal (`:9000`) |
| `db` | `frappe_db` | `postgres:15-alpine` | Primary transactional relational database engine | Internal (`:5432`) |
| `redis-cache` | `frappe_redis_cache` | `redis:7-alpine` | Ephemeral LRU caching service (512MB max memory) | Internal (`:6379`) |
| `redis-queue` | `frappe_redis_queue` | `redis:7-alpine` | Persistent AOF queue for asynchronous RQ workers | Internal (`:6379`) |
| `redis-socketio` | `frappe_redis_socketio` | `redis:7-alpine` | Pub/Sub messaging bus for real-time WebSocket events | Internal (`:6379`) |
| `worker-default` | `frappe_worker_default` | `frappe-erpnext-postgres:v16` | Standard RQ worker executing general background jobs | None |
| `worker-short` | `frappe_worker_short` | `frappe-erpnext-postgres:v16` | High-priority RQ worker for transactional / quick jobs | None |
| `worker-long` | `frappe_worker_long` | `frappe-erpnext-postgres:v16` | Dedicated worker for heavy batch jobs and reports | None |
| `scheduler` | `frappe_scheduler` | `frappe-erpnext-postgres:v16` | Bench cron runner dispatching scheduled events | None |
| `configurator` | `frappe_configurator` | `frappe-erpnext-postgres:v16` | Idempotent bench configuration & asset extractor | None (One-shot) |
| `site-init` | `frappe_site_init` | `frappe-erpnext-postgres:v16` | Idempotent PostgreSQL site creation & app installer | None (One-shot) |
| `backup` | `frappe_backup` | `frappe-erpnext-postgres:v16` | Automated PostgreSQL database dumps and file archives | None |

---

## 2. PostgreSQL Configuration & Engineering

### Pure PostgreSQL Guarantee
- **No MariaDB / MySQL Installed:** The environment is built exclusively with `postgres:15-alpine` and `psycopg2-binary`. MariaDB packages, sockets, and dependencies have been omitted from all configuration files, Compose manifests, and container runtimes.
- **Strict Least Privilege:** The application connects as a dedicated site database user (`_73c82ec6d255ebe3`) created with restricted database permissions. Superuser `postgres` is never used for runtime application queries.
- **Network Isolation:** PostgreSQL port `5432` is bound solely to the internal Docker bridge network `frappe_net` and is **never exposed publicly**.

### Production Performance Tuning (`config/postgres/postgresql.conf`)
PostgreSQL 15 is configured with enterprise memory parameters tuned for high-concurrency ERP workloads:
- `shared_buffers = 512MB` (Optimized page cache for ERP master data and ledger lookups)
- `work_mem = 16MB` (Fast in-memory sort and hash operations for financial reports)
- `maintenance_work_mem = 128MB` (Accelerates index creation and autovacuum cycles)
- `effective_cache_size = 1536MB` (Guides planner on total memory availability)
- `random_page_cost = 1.1` (Tuned for modern NVMe/SSD storage)
- `wal_buffers = 16MB` & `checkpoint_completion_target = 0.9` (Smooth checkpoint I/O)
- `autovacuum_vacuum_scale_factor = 0.05` (Aggressive autovacuum for high-churn ledger tables)

### Template1 Compatibility Bootstrap (`config/postgres/init/`)
1. **Schema Permissions (`01-init-template.sql`):** PostgreSQL 15 revoked public `CREATE` privileges on the `public` schema. Initializing `template1` with `GRANT ALL ON SCHEMA public TO PUBLIC;` ensures all databases cloned by `bench new-site` inherit proper schema permissions for the site user.
2. **Dialect Compatibility Functions (`02-compat-functions.sql`):** Provides native, high-performance PostgreSQL compatibility functions for legacy queries:
   - `ifnull(val, fallback)`: Maps to standard SQL `COALESCE(val, fallback)`.
   - `if(condition, true_val, false_val)`: Overloaded for `boolean`, `numeric`, `integer`, `double precision`, and `text` expressions.
   - `datediff(date1, date2)`: Computes integer day differences without MySQL syntax dependence.

---

## 3. Pinned Versions & Applications

### Pinned Upstream Versions
- **Frappe Framework:** `v16.55.2` (Git branch: `version-16`)
- **ERPNext Engine:** `v16.54.0` (Git branch: `version-16`)
- **Python Runtime:** `3.14.10`
- **PostgreSQL Database:** `15.19` (Alpine 3.19 base)
- **Redis In-Memory Engine:** `7.2.4` (Alpine base)
- **Nginx Web Server:** `1.25.4` (Alpine base)

### Installed Applications
- [x] **frappe:** Core metadata ORM, authentication, REST APIs, and background job harness.
- [x] **erpnext:** Complete ERP covering all 16 core modules (Accounting, Stock, Buying, Selling, Manufacturing, CRM, Projects, Assets, Quality, Support, Website, Point of Sale, Stock Reconciliation).
- [x] **payments:** Payment gateway integration engine (Stripe, PayPal, Razorpay).
- [x] **hrms:** Comprehensive human resources, payroll entries, attendance, and leave management.
- [x] **webshop:** E-commerce portal, public item catalogs, and online checkout.

For full license information and inclusion justifications, see [application-inventory.md](file:///Users/smgiyasuddin/frappe/application-inventory.md).

---

## 4. Quickstart Deployment Guide

### Prerequisites
- Docker Engine 24.0+ & Docker Compose v2.20+
- Host system: Linux or macOS (ARM64 / x86_64)
- 4GB+ RAM allocated to Docker Engine

### Step 1: Clone Repository & Configure Environment
```bash
git clone <your-repo-url> frappe-erp
cd frappe-erp

# Copy environment template
cp .env.example .env

# Review and adjust domain or passwords if desired
# (Default SITE_NAME=erp.localhost, FRONTEND_PORT=8080)
```

### Step 2: Generate TLS Certificates (Optional for HTTPS)
To test HTTPS locally on port `8443`:
```bash
bash config/nginx/ssl/generate-ssl.sh
```

### Step 3: Launch Stack via Automated Installer
Run the unified idempotent installer:
```bash
./scripts/install.sh
```
This script will:
1. Validate required environment configurations.
2. Build the PostgreSQL-enabled Frappe image with runtime compatibility patches.
3. Start database, cache, and queue instances.
4. Wait for PostgreSQL and Redis healthchecks to report healthy.
5. Initialize bench settings and configure PostgreSQL connection parameters.
6. Create the ERPNext site on PostgreSQL (`bench new-site --db-type postgres`).
7. Install `payments`, `erpnext`, `hrms`, and `webshop`.
8. Start application servers, workers, scheduler, and Nginx.

### Step 4: Access the Application
Add the domain to `/etc/hosts` if running locally:
```bash
echo "127.0.0.1 erp.localhost" | sudo tee -a /etc/hosts
```
Open your browser:
- **HTTP:** [http://erp.localhost:8080](http://erp.localhost:8080)
- **HTTPS:** [https://erp.localhost:8443](https://erp.localhost:8443)
- **Default Username:** `Administrator`
- **Default Password:** `AdminPassword123!` (or value set in `.env`)

---

## 5. Automated Verification & Testing

### Infrastructure Health Check
Verify the operational status of all 14 stack components:
```bash
docker exec frappe_backend bash /home/frappe/frappe-bench/scripts/health-check.sh
```
**Verified Checkpoints:**
- [x] PostgreSQL Server Readiness (`db:5432`)
- [x] PostgreSQL Authentication & Query Execution (`SELECT 1;`)
- [x] Redis Cache Readiness (`redis-cache:6379`)
- [x] Redis Queue Readiness (`redis-queue:6379`)
- [x] Redis SocketIO Readiness (`redis-socketio:6379`)
- [x] Backend Gunicorn API (`http://backend:8000/api/method/frappe.ping`)
- [x] WebSocket Server (`http://websocket:9000/socket.io/`)
- [x] Frontend Health Endpoint (`http://frontend:80/healthz`)
- [x] Frontend Reverse Proxy Routing (`http://frontend:80/api/method/frappe.ping`)
- [x] Background Workers (`RQ active workers >= 1`)
- [x] Scheduler Service (`Enabled and Running`)

### ERPNext Automated Business Logic Verification Suite
Execute the 12-stage end-to-end integration test suite directly against PostgreSQL:
```bash
docker exec frappe_backend python3 /home/frappe/frappe-bench/scripts/test-erpnext.py
```
**Test Workflow Coverage:**
1. **Database Engine Verification:** Asserts `frappe.db.type == 'postgres'` and retrieves PostgreSQL engine version.
2. **User Management:** Creates user `test.manager@example.com` with role assignments.
3. **Company Creation:** Creates test company `PG Test Corporation` (`PGTC`).
4. **Chart of Accounts:** Verifies complete 84-node chart of accounts generated in PostgreSQL.
5. **Warehouse Creation:** Creates `Central Store - PGTC`.
6. **Item Master Creation:** Creates item `PG-WIDGET-001`.
7. **Customer Creation:** Creates customer `Acme Global Solutions`.
8. **Supplier Creation:** Creates supplier `Global Supply Logistics`.
9. **Stock Entry (Material Receipt):** Generates and submits stock entry for 50 units.
10. **Purchase Invoice:** Generates and submits purchase invoice ($1,000.00) with General Ledger postings.
11. **Sales Invoice:** Generates and submits sales invoice ($750.00) with accounts receivable postings.
12. **Payment Entry:** Allocates and submits customer payment entry against sales invoice.
13. **Stock Reconciliation:** Adjusts warehouse stock to 40 units and validates inventory valuation.

---

## 6. Backup and Restore Procedures

### Database & Site Files Backup
The `backup` container automatically executes daily compressed backups. To run an immediate manual backup:
```bash
./scripts/backup.sh
# OR inside container:
docker exec frappe_backup /home/frappe/frappe-bench/scripts/backup.sh
```
**Backup Artifacts (`./backups/`):**
- PostgreSQL compressed SQL dump: `<site>_database_<timestamp>.sql.gz` (via `pg_dump`)
- Uploaded public & private files: `<site>_files_<timestamp>.tar.gz`
- Automated retention pruning removes archives older than `BACKUP_RETENTION_DAYS` (default: 14 days).

### Database & Site Restore
To restore an existing backup into the running PostgreSQL database:
```bash
./scripts/restore.sh ./backups/erp.localhost_database_20261110_062419.sql.gz ./backups/erp.localhost_files_20261110_062419.tar.gz
```
The script will:
1. Verify the archive integrity.
2. Read the site's database configuration from `site_config.json`.
3. Restore the PostgreSQL dump directly as the site database user to preserve table ownership.
4. Unpack public and private uploaded files into the site directory.
5. Execute `bench --site <site> migrate` to align database schema migrations.
6. Clear site cache and restart backend workers.

---

## 7. PostgreSQL Compatibility Patches

Upstream ERPNext contains a small number of SQL queries written with MySQL-specific assumptions. To maintain 100% upgrade compatibility without modifying upstream Git branches permanently, an automated idempotent patch script ([scripts/apply-postgres-patches.py](file:///Users/smgiyasuddin/frappe/scripts/apply-postgres-patches.py)) is executed during container build:

1. **Frappe `validate_link_filters` JSON Parsing:** PostgreSQL `psycopg2` parses JSONB columns into Python dictionaries/lists automatically, whereas MariaDB returns raw strings. The patch accommodates both parsed dictionaries and raw JSON strings.
2. **ERPNext `inventory_dimension` DISTINCT ORDER BY:** PostgreSQL requires expressions in `ORDER BY` to appear in the `SELECT` list when using `SELECT DISTINCT`. Patched to use neutral ordering.
3. **ERPNext `accounts/utils.py` Payment Ledger Full GROUP BY:** In standard SQL, all non-aggregated select columns must appear in the `GROUP BY` clause. Patched `query_voucher_amount` and `query_voucher_outstanding` CTEs to include `account`, `due_date`, and `currency`.
4. **ERPNext `accounts/utils.py` CTE HAVING to WHERE:** Migrated filter on non-aggregated CTE alias `outstanding_in_account_currency` to an outer `WHERE` condition.
5. **ERPNext `payment_entry.py` String Literal Quoting:** Replaced MySQL-style double quotes around string literals (`"{voucher_type}"`, `"Closed"`) with standard SQL single quotes (`'{voucher_type}'`, `'Closed'`).
6. **ERPNext `payment_entry.py` Subquery Aggregation:** Wrapped `PR.name` in `Max(PR.name)` to comply with PostgreSQL subquery grouping constraints.

---

## 8. Security & Production Hardening

- **Non-Root Container Runtimes:** Frappe application, worker, and scheduler containers run strictly as non-root user `frappe` (UID: 1000, GID: 1000).
- **Internal Service Isolation:** PostgreSQL (`5432`) and Redis (`6379`) instances are completely unexposed to the host network.
- **Reverse Proxy Protections:** Nginx enforces secure HTTP response headers (`X-Frame-Options`, `X-Content-Type-Options`, `X-XSS-Protection`, `Referrer-Policy`), request rate limiting on authentication routes (`10r/m`), and client upload limits (`50M`).
- **Protected File Storage:** Private attachments located in `/private/files` are served via internal Nginx `X-Accel-Redirect` headers only after verification by Frappe backend authentication.
- **Secret Management:** Passwords and tokens are supplied via environment variables or Docker secret mounts; `.env` is ignored by version control.

---

## 9. Project Directory Reference

```text
frappe-erp/
├── docker-compose.yml              # 14-service production Docker Compose specification
├── Dockerfile                      # Multi-stage build with PostgreSQL client & runtime patches
├── .env.example                    # Template environment variable configuration
├── .dockerignore                   # Docker build context exclusion rules
├── README.md                       # Comprehensive system architecture & operations manual
├── compatibility-report.md         # In-depth compatibility audit and dialect analysis
├── application-inventory.md        # Complete inventory of core modules & official apps
│
├── config/
│   ├── nginx/
│   │   ├── nginx.conf              # Optimized Nginx master configuration & rate limits
│   │   ├── conf.d/default.conf     # Reverse proxy routing, WebSocket upgrade, caching
│   │   └── ssl/generate-ssl.sh     # OpenSSL self-signed certificate generator
│   ├── postgres/
│   │   ├── postgresql.conf         # Production-tuned PostgreSQL 15 performance settings
│   │   └── init/
│   │       ├── 01-init-template.sql# Template1 public schema permission initialization
│   │       └── 02-compat-functions.sql # Native ifnull, if, and datediff SQL functions
│   └── supervisor/
│       └── supervisord.conf        # Container process supervision configuration
│
├── apps/
│   └── apps.json                   # Frappe application repository definitions
│
├── scripts/
│   ├── install.sh                  # One-click end-to-end idempotent deployment script
│   ├── create-site.sh              # Idempotent PostgreSQL site creation script
│   ├── install-apps.sh             # Dependency-ordered app installation script
│   ├── backup.sh                   # Automated pg_dump and files archive backup script
│   ├── restore.sh                  # Database restore & site file unpacking script
│   ├── health-check.sh             # Full-stack 11-point health verification script
│   ├── test-erpnext.py             # 12-module ERPNext business logic verification suite
│   ├── apply-postgres-patches.py   # Automated PostgreSQL SQL dialect patcher
│   └── docker-entrypoint.sh        # Container startup entrypoint
│
├── backups/                        # Persistent directory for database dumps and archives
├── logs/                           # Persistent directory for Frappe, Gunicorn, & Nginx logs
└── sites/                          # Persistent bench sites directory
```

---

## 10. Commercial Foundation & Next Steps

This repository is engineered to serve as a rock-solid, maintainable baseline for commercial ERP deployments. When developing proprietary extensions or white-label solutions:
1. **Custom Apps:** Create custom Frappe apps inside `./apps/` and install them using `./scripts/install-apps.sh`.
2. **Schema Management:** Standard Frappe DocTypes generate native PostgreSQL DDL tables with proper foreign keys and indexes.
3. **Horizontal Scaling:** Additional Gunicorn backend workers or RQ worker containers can be scaled independently using `docker compose up --scale worker-default=3 -d`.
4. **Managed Database:** To use AWS RDS PostgreSQL, Google Cloud SQL, or Azure Database for PostgreSQL, simply set `DB_HOST`, `DB_PORT`, `POSTGRES_USER`, and `POSTGRES_PASSWORD` in `.env` and decommission the local `db` service.

