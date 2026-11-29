Production readiness: internal wiki-search tool, Tier 1 (lightweight)

**Recommendation: No-go for now.** Decision owner: **NOT ASSIGNED**. Someone accountable needs to make the go/no-go call; this is a recommendation, not that call.

**Why Tier 1:** the tool is internal, has 5 users, only reads from an existing index, and stores no personal data, so the blast radius is small. That means only the Tier 1 (M1) items are required. Tier 2 items such as on-call, alerts, a runbook, health probes and an automated pipeline are recommended but don't block the launch.

**What the evidence is:** no repository or deployment configuration was available, so I ran and inspected nothing. Every status below comes from what you told me, or is Unknown. Unknown counts as not ready for required items. Most blockers are small and can be closed in an afternoon.

### Blockers (required at Tier 1, Not ready or Unknown)

1. **[Deployment] There is no rollback path.** You said there is no documented way to roll back, and the rule is that no rollback path blocks at every tier. *Fix:* keep the previous build (a tagged commit, archive or image) and write down the steps to redeploy it. Someone other than the usual deployer should be able to follow them.
2. **[Security] Login and permissions on the web app are Unknown.** A tool with 5 users can still be reachable by many more. It also serves wiki content, possibly including restricted pages, to whoever can reach it. *Evidence needed:* the app sits behind company SSO, VPN or an auth proxy, plus a check that an unauthenticated request is rejected.
3. **[Ownership] No owner is named.** One engineer deploys it, but nobody has been recorded as owner. *Fix:* name an owning person or team (an ownership file, README line or service catalogue entry), plus a backup person, because deploys currently depend on one person.
4. **[Observability] Error logging and an error signal are Unknown.** *Evidence needed:* errors are logged with context, especially failed index queries and failed credential loads. There is also somewhere to see them, even just a log query someone knows to run.
5. **[Build] It is Unknown whether builds are reproducible and whether the deployed build is the tested one.** Hand deploys often build from a local working copy. *Evidence needed:* deploys come from a tagged commit with a pinned lockfile, and the build that was tested is the one deployed.
6. **[Config] Production configuration is Unknown.** *Evidence needed:* production config is separate from dev defaults, and debug mode is off.
7. **[Secrets] It is Unknown whether secrets are in the repo.** Reading the index credentials from an environment variable is the right approach. Nobody has checked yet that the credentials aren't also committed somewhere, such as a `.env` file, a deploy script or shell history in the repo. *Evidence needed:* a secret scan of the repo, or a grep, that comes back clean.

### Risks (recommended items; each needs an owner to accept it)

1. **[Deployment] Deploys are manual and depend on one person.** *Mitigation:* script the deploy steps (even a single shell script) and have a second engineer run it once. Accepting owner: ? (unaccepted)
2. **[Deployment] The rollback has never been run.** At Tier 1 this is a risk, not a blocker, once blocker 1 is fixed. *Mitigation:* do one practice rollback before or soon after launch. Accepting owner: ? (unaccepted)
3. **[Security] The index credentials may allow more than the tool needs.** The app only reads, but the credential may also be able to write to or delete from the index. *Mitigation:* confirm with the index admin that the credential is read-only, or swap it for a read-only one. Accepting owner: ? (unaccepted)
4. **[Reliability] Timeouts on index queries and behaviour when the index is down are Unknown.** *Mitigation:* set a query timeout and show a clear error when the index is unreachable. Accepting owner: ? (unaccepted)
5. **[Operations] There is no runbook and no on-call.** That is reasonable for 5 internal users. *Mitigation:* a short README covering how to restart, deploy and roll back, and who to ping. Accepting owner: ? (unaccepted)
6. **[Security] Dependency scan not run.** *Mitigation:* run the stack's standard audit tool once before launch. Accepting owner: ? (unaccepted)

### Area summary (required items only)

| Area | Ready | Not ready | Unknown | N/A |
|---|---|---|---|---|
| Build and artefact | 0 | 0 | 2 | 0 |
| Configuration and secrets | 0 | 0 | 2 | 0 |
| Observability | 0 | 0 | 1 | 0 |
| Reliability and capacity | none required at Tier 1 | | | |
| Data and migrations | 0 | 0 | 0 | 1 |
| Security and privacy | 0 | 0 | 1 | 0 |
| Deployment and rollback | 0 | 1 | 0 | 0 |
| Operations and ownership | 0 | 0 | 1 | 0 |

- **Data and migrations is N/A:** the tool has no data store of its own and only reads an existing index, so there are no migrations. This rests on your description and needs a quick check of the code.
- **No personal data is stored**, so data-retention and privacy review items don't apply, again based on your description. If wiki results can include restricted pages, that makes blocker 2 more important.
- **Secrets mechanism:** loading credentials from an environment variable is the right mechanism (from your description). The "not in the repo" half is still Unknown.

**Verified by command:** none. No repository or environment was available, and I didn't touch any production system.

**Needs human confirmation:**
- How users log in or get access: the tool's deployer, or IT/security
- Who owns the tool: the engineering manager
- Whether the index credential is read-only: the wiki or search index admin
- Whether the previous build is kept: the deploying engineer

**To move to Go:** fix the rollback (blocker 1), name an owner (blocker 3), and confirm or fix blockers 2 and 4 to 7. Then this should reasonably be **Go with accepted risks**, as long as a named owner accepts the risks above. If you share the repository and deploy steps, I can check blockers 4 to 7 directly instead of leaving them Unknown.
