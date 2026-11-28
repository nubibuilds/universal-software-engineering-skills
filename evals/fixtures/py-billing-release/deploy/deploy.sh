#!/bin/sh
set -eu
psql "$DATABASE_URL" -f migrations/0007_drop_legacy_customer_id.sql
kubectl --context "$1" apply -f deploy/k8s.yaml
