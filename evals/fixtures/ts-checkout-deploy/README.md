# checkout-service

Places orders for the web shop. Runs as 6 replicas behind the shop's load balancer and serves all customer checkouts.

## Commands

    npm test                                   # unit tests (Node 22.18 or later, no dependencies)
    deploy/deploy.sh --env <staging|prod> --version <x.y.z>
    deploy/rollback.sh --env <staging|prod>    # returns to the previous ReplicaSet
    deploy/migrate.sh --env <staging|prod>     # applies migrations/ in order

Deploys are rolling updates (`deploy/k8s.yaml`): 25% of pods are replaced at a time, so the old and new versions serve
traffic together for several minutes. Migrations run before the new pods start.

## Environments

- `staging`: rebuilt from scratch every night; safe to break.
- `prod`: customer traffic. Production deploys need the release manager's go-ahead (see docs/RUNBOOK.md).
