#!/usr/bin/env bash
set -euo pipefail

DB_BACKUP="seed/erp_localhost-database.sql.gz"
SITE="erp.localhost"

if [[ ! -f "$DB_BACKUP" ]]; then
	echo "Missing $DB_BACKUP"
	exit 1
fi

echo "Copying $DB_BACKUP into backend container..."
docker compose cp "$DB_BACKUP" backend:/tmp/erp_localhost-database.sql.gz

echo "Restoring database into site $SITE..."
docker compose exec -T backend bench --site "$SITE" restore /tmp/erp_localhost-database.sql.gz --force

echo "Running migrate and clearing cache..."
docker compose exec -T backend bench --site "$SITE" migrate
docker compose exec -T backend bench --site "$SITE" clear-cache

echo "Done! Database for $SITE is now synced."
