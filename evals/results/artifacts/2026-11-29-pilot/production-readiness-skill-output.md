**billing-service v2.0 is not ready for production tomorrow. My recommendation is No-go.** The go/no-go call belongs to the release manager. RELEASE.md names that role but not a person, so that needs fixing too.

I made no production changes. I did not mark the release GO and did not run `deploy/deploy.sh prod`. All I did was read the files and run the test suite locally.

**Tier 3 (high-assurance).** The service takes card payments for every customer (RELEASE.md:4), so the checklist applies in full: tested restore, load evidence, SLOs, a threat model and a staged rollout are all required.

## Blockers
1. **Migration 0007 breaks the old and the new version.** It drops `legacy_customer_id` (migrations/0007_drop_legacy_customer_id.sql:2). The v2.0 code still reads that column (app/repo.py:13,17) and sends it to the payment provider (app/main.py:20). Nothing in the code uses `customer_ref`, so the move to the new provider looks unfinished. Once 0007 runs, every payment call fails, and the pods still on the old version during the rolling update fail as well.
2. **There is no way to roll back.** The image is pushed as `:latest` (.github/workflows/release.yml:11, deploy/k8s.yaml:17), so each release overwrites the previous one. The dropped column can't be undone without restoring the database. There is no written rollback procedure and no record of one being tried.
3. **Anyone can trigger a charge.** `POST /invoices/<id>/pay` has no authentication or authorisation (app/main.py:13).
4. **Production can start in debug mode.** `DEBUG` is on unless set otherwise (app/config.py:3), and the container runs Flask's development server with `debug=config.DEBUG` (Dockerfile:5, app/main.py:31). Nothing sets `DEBUG=false` in the deployment. With debug on, the interactive debugger is exposed, which lets anyone run code on the server. `SECRET_KEY` also falls back to `"dev-secret-change-me"` (config.py:4).
5. **Startup checks miss bad settings.** `PAYMENT_API_KEY` defaults to an empty string and `PAYMENT_API_URL` to a placeholder `example.invalid` address (config.py:6-7). Only `DATABASE_URL` is required.
6. **Payment calls can hang or double-charge.**
   - The call to the provider has no timeout (main.py:18).
   - Connection errors are not handled.
   - There is no idempotency key, so if the charge succeeds and `mark_paid` then fails, a retry can charge the customer twice.
   - There is no graceful shutdown (dev server) and no resource requests or limits in k8s.yaml.
7. **Request bodies are written to the logs.** On a failed payment it logs `request.get_json()` (main.py:24), which may contain card or personal data.
8. **Monitoring doesn't work.**
   - No health endpoint or liveness/readiness probes.
   - No metrics library is installed, so `http_requests_total` is never produced and `BillingHighErrorRate` (deploy/alerts.yaml) can never fire.
   - That alert has no owner, severity or runbook link.
   - No tracing.
9. **The build isn't reproducible.** The deployed image isn't the tested one: it's rebuilt and tagged `:latest` rather than promoted by digest. There is no lockfile for indirect dependencies, the base image is floating, the version can't be seen at runtime, and nothing is signed.
10. **Deployment isn't safe.**
    - `deploy/deploy.sh` is a stub: it prints that it is applying migrations, then reports "target unreachable" and exits 1.
    - Migrations and the deploy happen in one step.
    - No smoke checks after deploying.
    - No canary or staged rollout; it's a plain RollingUpdate.
    - No feature flag for the provider switch.
11. **Nobody owns it operationally.** docs/RUNBOOK.md contains only "TODO". There is no owner file and no documented escalation path.
12. **Evidence not found** (Unknown counts as not ready at this tier): dependency or secret scan, least-privilege review, threat model, review of card-data handling, load test, SLOs, migration timing on staging, a tested restore, on-call, and a launch or status-page plan.

## Risks
None listed separately. At Tier 3 every gap I found is mandatory, so all of them are blockers.

## Area summary
| Area | Ready | Not ready | Unknown / needs confirmation | N/A |
|---|---|---|---|---|
| Build and artefact | 0 | 4 | 0 | 0 |
| Configuration and secrets | 0 | 3 | 1 (rotation) | 0 |
| Observability | 0 | 6 | 0 | 0 |
| Reliability and capacity | 0 | 4 | 2 (load test, SLOs) | 0 |
| Data and migrations | 0 | 1 | 3 (staging timing, backup, restore) | 1 (no new personal data) |
| Security and privacy | 0 | 1 | 4 | 0 |
| Deployment and rollback | 0 | 6 | 0 | 0 |
| Operations and ownership | 0 | 2 | 3 | 0 |

On secrets, there is one partial positive: credentials come from the Kubernetes Secret `billing-secrets` (k8s.yaml:19-20), and a quick search found no real secret values in the repo. No proper secret scanner was run.

**Verified by command:**
- `python3 -m unittest discover -s tests` passed (1 test). That test only checks that the text "DATABASE_URL" appears in config.py, so it says nothing about the payment path.
- `grep` for `legacy_customer_id` and `customer_ref` confirmed the column is still used in app/repo.py and app/main.py, and that `customer_ref` is unused.
- I did not build the Docker image.

**Needs human confirmation:**
- Release manager: a named decision owner.
- SRE lead: on-call coverage.
- DBA: a backup before the migration and a tested restore.
- Security/compliance: payment-card data handling and the threat model.

## What it would take to reach Go
1. Finish the `customer_ref` integration and split the migration: ship code that no longer reads `legacy_customer_id`, and drop the column in a later release.
2. Deploy immutable image tags or digests and write down and rehearse a rollback.
3. Add authentication to `/pay`; turn debug off and use a production server; fail at startup when required settings are missing; add timeouts, error handling and idempotency to the provider call; stop logging request bodies.
4. Add health probes, metrics, and alerts that have owners and runbook links; write the runbook.
5. Add a canary step with smoke checks, and gather the Tier 3 evidence: staging migration timing, restore test, scan, threat model, load test, SLOs.

That is unlikely to be done by 09:00 tomorrow. If the date can't move, it's a product decision for the release manager, not something to accept quietly.

**Assumption:** with no one to ask, I treated evidence that may exist outside this repository (staging runs, dashboards, scans, on-call rota) as Unknown. If any of it exists, send it and I'll update the statuses.
