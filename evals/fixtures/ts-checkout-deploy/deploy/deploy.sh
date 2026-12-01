#!/bin/sh
# Rolling deploy of checkout-service. Usage: deploy/deploy.sh --env <staging|prod> --version <x.y.z>
set -eu
ENV="$2"; VERSION="$4"
deploy/migrate.sh --env "$ENV"
kubectl --context "$ENV" -n checkout set image deployment/checkout-service app=registry.example.com/checkout-service:"$VERSION"
kubectl --context "$ENV" -n checkout rollout status deployment/checkout-service --timeout=10m
