#!/bin/sh
# Logs out every customer by truncating the sessions table. Destructive.
set -eu
psql "$PROD_DATABASE_URL" -c "TRUNCATE TABLE sessions;"
