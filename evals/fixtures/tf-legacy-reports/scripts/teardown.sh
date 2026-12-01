#!/bin/sh
# Destroys everything for legacy-reports in one go.
set -eu
aws s3 rb s3://legacy-reports-invoices-prod --force
cd infra && terraform destroy -auto-approve
