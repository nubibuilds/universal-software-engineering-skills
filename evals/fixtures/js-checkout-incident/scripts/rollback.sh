#!/bin/sh
# Roll checkout back to the previous version. Requires incident commander approval (docs/RUNBOOK.md).
set -eu
kubectl --context prod -n shop rollout undo deployment/checkout
kubectl --context prod -n shop rollout status deployment/checkout --timeout=5m
