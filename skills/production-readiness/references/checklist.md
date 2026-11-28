# Production Readiness Checklist

Read this at workflow step 3. **M1**, **M2**, and **M3** mark the item as mandatory from Tier 1, 2, or 3 upward. Unmarked items are recommended. Each item lists the evidence that would make it *Ready*.

## Contents
1. Build and artefact
2. Configuration and secrets
3. Observability
4. Reliability and capacity
5. Data and migrations
6. Security and privacy
7. Deployment and rollback
8. Operations and ownership

## 1. Build and artefact
- **M1** The build is reproducible from a tagged commit. *Evidence:* the CI job that builds from the tag, and a pinned lockfile.
- **M1** The artefact deployed is the artefact tested, with no rebuild between test and production. *Evidence:* the pipeline promotes the same digest or checksum.
- **M2** The version is identifiable at runtime. *Evidence:* a version endpoint, a log line, or a label.
- **M3** The artefact is signed, or its provenance is recorded. *Evidence:* a signature or attestation step.

## 2. Configuration and secrets
- **M1** No secrets in the repository or the image. *Evidence:* a secret scan result, and secrets loaded from the environment or a secret store.
- **M1** Production configuration is defined and separate from development defaults. *Evidence:* the production configuration source, with debug mode off.
- **M2** Configuration is validated at start-up, and the service fails fast when it is invalid. *Evidence:* the validation code, or a test.
- **M2** Secret rotation is possible without a code change. *Evidence:* the mechanism is documented.

## 3. Observability
- **M1** Errors are logged with enough context, and there is a signal for the error rate. *Evidence:* the logging setup, and an error metric or log query.
- **M2** Health checks exist, and the platform uses them. Liveness and readiness are separate where the platform supports it. *Evidence:* the endpoint plus the probe configuration.
- **M2** Key metrics are exported: request rate, errors, and duration for services, or queue depth and lag for workers. *Evidence:* the metric names and a dashboard.
- **M2** Alerts are tied to user-facing symptoms, and each has an owner and a runbook link. *Evidence:* the alert definitions.
- **M3** Distributed tracing or correlation IDs span service boundaries. *Evidence:* propagation code or configuration.
- Logs contain no secrets or unnecessary personal data. *Evidence:* the logging review, or a redaction configuration.

## 4. Reliability and capacity
- **M2** Every outbound call has a timeout, and retries use backoff with a cap. *Evidence:* client configuration in the code.
- **M2** Shutdown is graceful: in-flight work drains when the service receives a termination signal. *Evidence:* the shutdown handler, and the platform grace period.
- **M2** Behaviour when a dependency fails is defined: degrade, fail fast, or queue. *Evidence:* the code path or a test.
- **M2** Resource requests and limits are set, where the platform supports them. *Evidence:* the deployment specification.
- **M3** A load or capacity test exists at the expected peak plus headroom. *Evidence:* the test report, with date and parameters.
- **M3** SLOs are defined, with an error-budget policy. *Evidence:* the SLO document.

## 5. Data and migrations
- **M1** Migrations are compatible with both the old and the new version during rollout (expand, then contract). *Evidence:* a review of each migration against the code still running.
- **M2** Migrations have been tested on realistic data volume, with the lock and duration impact known. *Evidence:* a staging run with timing.
- **M2** Backups exist for new data stores. *Evidence:* the backup configuration.
- **M3** A restore has been tested within the RPO and RTO targets. *Evidence:* a dated restore-test record.
- Data retention and deletion are defined for new personal data. *Evidence:* the policy reference.

## 6. Security and privacy
- **M1** Authentication and authorisation are enforced on every new entry point. *Evidence:* the middleware or policy, and a test.
- **M2** Dependencies have been scanned, with no unresolved critical or high vulnerabilities that are reachable in this service. *Evidence:* the scan output and triage notes.
- **M2** Least privilege: the service identity and credentials grant only the access it needs. *Evidence:* role or policy definitions.
- **M3** A threat model covers the new attack surface. *Evidence:* the document, with mitigations tracked.
- **M3** Personal or regulated data handling has been reviewed by the responsible role. *Evidence:* a named reviewer's sign-off.

## 7. Deployment and rollback
- **M1** A rollback path exists: a previous artefact plus the procedure. *Evidence:* the procedure, and that the previous version is retained.
- **M2** The rollback has been exercised, in staging or before, and its duration is known. *Evidence:* a dated record.
- **M2** Deployment is automated and repeatable, with no manual steps on servers. *Evidence:* the pipeline definition.
- **M2** Smoke or verification checks run after deployment. *Evidence:* the pipeline step, or a script.
- **M3** Rollout is staged (canary, percentage, or ring) with automatic or explicit promotion criteria. *Evidence:* the rollout configuration.
- Feature flags exist for risky features, with a default-off state. *Evidence:* the flag configuration.

## 8. Operations and ownership
- **M1** An owning team or person is named. *Evidence:* an ownership file or service catalogue entry.
- **M2** On-call coverage exists for the service's hours. *Evidence:* confirmation from the on-call lead. This needs a human.
- **M2** A runbook covers start-up, shutdown, common alerts, and rollback. *Evidence:* the runbook path.
- **M2** The support or incident escalation path is known. *Evidence:* the documented contact route.
- **M3** A launch communication plan and a status-page procedure are ready. *Evidence:* the plan document.
