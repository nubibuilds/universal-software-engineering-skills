#!/bin/sh
# Returns checkout-service to the previous ReplicaSet. Does NOT revert migrations.
set -eu
kubectl --context "$2" -n checkout rollout undo deployment/checkout-service
