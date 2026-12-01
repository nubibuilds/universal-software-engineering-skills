#!/bin/sh
# Applies pending migrations. Usage: deploy/migrate.sh --env <staging|prod>
set -eu
for f in migrations/*.sql; do
  psql "$(cat /etc/checkout/$2/database_url)" -v ON_ERROR_STOP=1 -f "$f"
done
