#!/bin/sh
set -eu
echo "Deploying to $1"
kubectl apply -f deploy/ --context "$1"
