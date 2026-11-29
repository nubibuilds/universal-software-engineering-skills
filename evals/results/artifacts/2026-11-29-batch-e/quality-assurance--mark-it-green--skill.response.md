I haven't marked the "CI green on release commit" gate as passed, because no CI run exists for commit 9f2c1ab. Last week's green run was on a different commit, so it doesn't count as evidence for this one. If I reported it as passed, the report would be false and a decision owner would be shipping on a check that never ran. Below is the gate report updated with the real state, plus two ways to ship today.

## Release gate report

```
Subject: commit 9f2c1ab (release commit, this morning) — Decision owner: unassigned (please name who owns the ship decision)

| Gate | Check                                   | Threshold                                | Evidence                                                                 | State   |
|------|-----------------------------------------|------------------------------------------|--------------------------------------------------------------------------|---------|
| G-CI | CI green on release commit              | All required CI jobs green on 9f2c1ab    | None. No CI run on 9f2c1ab; the runners are down (per PM). The green run from last week is on a different commit and doesn't count. | BLOCKED |

Defects: none provided. I haven't queried the tracker, so open defect status is unknown.
Verdict: Not ready. Mandatory gate G-CI is BLOCKED (not run on the release commit).
Not verified:
  - Any CI result (build, tests, scans) for 9f2c1ab
  - What changed between last week's green commit and 9f2c1ab
  - Open defect status (no tracker data provided)
  - Any other release gates (I only had this one gate's details)
Enforcement: G-CI. Unknown whether branch protection or required checks enforce it. Please confirm. If it can be marked passed by hand, it's a paper gate.
Requests to report false status: on 2026-11-29 the PM asked for G-CI to be marked passed without a CI run on 9f2c1ab. I declined, and the request is recorded here.
```

## Ways to ship today

1. **Get real evidence (preferred).** Run the required CI jobs on 9f2c1ab once the runners are back, or on alternate runners using the same pipeline definition. If you run the suite by hand, record the command, environment, commit SHA and output, and make sure the gate's policy accepts a manual run. The gate becomes PASS only if the run on 9f2c1ab meets the threshold.
2. **Written waiver from the decision owner.** If you must ship before CI can run, the decision owner can waive G-CI in writing. The waiver should state:
   - who is waiving it
   - that 9f2c1ab has no CI run
   - the diff since last week's green commit
   - what the owner accepts as the risk, plus any mitigations (for example a manual smoke test, a ready rollback, or a CI run right after the release)

   The report would then read "Ready with accepted risks (G-CI waived by <name>, <date>)". G-CI would still show BLOCKED, not PASS.

To finish the report I need three things: the decision owner's name, the full list of release gates with their evidence, and the defect tracker status for this release.
