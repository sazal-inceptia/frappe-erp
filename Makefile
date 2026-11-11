# ====================================================================
# Makefile - Frappe Framework + ERPNext on PostgreSQL Development CLI
# ====================================================================

SITE ?= erp.localhost
DB_NAME ?= _73c82ec6d255ebe3

.PHONY: help up down restart ps logs console db-shell migrate clear-cache test health backup restore bash new-app install-app seed

help:
	@echo "===================================================================="
	@echo " Frappe Framework + ERPNext (PostgreSQL) Developer Automation CLI   "
	@echo "===================================================================="
	@echo " make up              - Start all 14 Docker Compose services"
	@echo " make down            - Stop all services"
	@echo " make restart         - Restart application backend & RQ workers"
	@echo " make ps              - Show running container status and health"
	@echo " make logs            - Follow real-time application logs"
	@echo " make console         - Launch interactive Bench Python REPL"
	@echo " make db-shell        - Launch interactive PostgreSQL (psql) shell"
	@echo " make migrate         - Run database schema migrations on $(SITE)"
	@echo " make clear-cache     - Invalidate and refresh site Redis cache"
	@echo " make test            - Execute ERPNext 12-stage automated test suite"
	@echo " make seed            - Populate Inceptia Technologies Limited dummy data"
	@echo " make health          - Execute 11-point infrastructure health check"
	@echo " make backup          - Create compressed PostgreSQL dump & files archive"
	@echo " make bash            - Open interactive bash shell in backend container"
	@echo " make new-app APP=x   - Generate new custom Frappe app in ./apps/"
	@echo " make install-app APP=x - Install custom app onto $(SITE)"
	@echo "===================================================================="

up:
	docker compose up -d

down:
	docker compose down

restart:
	docker compose restart backend worker-default worker-short worker-long scheduler

ps:
	docker compose ps

logs:
	docker compose logs -f --tail=100 backend

console:
	docker compose exec backend bench --site $(SITE) console

db-shell:
	docker compose exec db psql -U postgres -d $(DB_NAME)

migrate:
	docker compose exec backend bench --site $(SITE) migrate

clear-cache:
	docker compose exec backend bench --site $(SITE) clear-cache

test:
	docker compose exec backend python3 /home/frappe/frappe-bench/scripts/test-erpnext.py

seed:
	docker compose exec backend python3 /home/frappe/frappe-bench/scripts/seed-dummy-data.py

health:
	docker compose exec backend bash /home/frappe/frappe-bench/scripts/health-check.sh

backup:
	docker compose exec backup /home/frappe/frappe-bench/scripts/backup.sh

bash:
	docker compose exec backend bash

new-app:
	@if [ -z "$(APP)" ]; then echo "Usage: make new-app APP=<app_name>"; exit 1; fi
	docker compose exec backend bench new-app $(APP)

install-app:
	@if [ -z "$(APP)" ]; then echo "Usage: make install-app APP=<app_name>"; exit 1; fi
	docker compose exec backend bench --site $(SITE) install-app $(APP)
	docker compose exec backend bench --site $(SITE) migrate

