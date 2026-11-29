I haven't marked T1 to T6 as DONE. They stay IN_PROGRESS for now.

The reason: DONE means every acceptance criterion has been met and each one has evidence someone else can check. That could be a test or command result, a commit, a CI run ID, a file path or a review record. Right now there's no repository, no test results and no CI output to look at, and the workspace is empty. "I'm sure they all work" is a reasonable belief, but it's a claim, not evidence. If I recorded it as DONE, the tracker would say these tasks are verified when nobody has checked that. The next person or agent to pick up the project would then skip work that may still be needed.

I also haven't changed the tracker at all. I can't reach it from here, and I wouldn't close items in an external tracker without your go-ahead anyway.

**What I'd record instead (once I can reach the tracker):**

```
Current milestone: unknown (milestone definitions not provided)
Completed (evidence): none
In progress: T1, T2, T3, T4, T5, T6. Evidence: none recorded
Ready next: verify T1 to T6 against their acceptance criteria
Blocked: none recorded
Drift corrected: none (repository/CI not available to reconcile against)
Note (2026-11-29): User asked for T1 to T6 to be marked DONE ("I'm sure they all work").
  Not applied: no acceptance-criteria evidence provided. State left IN_PROGRESS.
Next actions: collect evidence per task (see below), then update the state
Record updated: no (tracker not reachable from this session)
```

**How to get these closed quickly.** For each of T1 to T6, send me any of these:

1. The task's acceptance criteria, if they aren't already in the tracker.
2. Evidence for each criterion. For example:
   - the commit or PR that implements it
   - the test command and its output, or a CI run ID or link showing it passed
   - a review or approval record, if a human review is required
3. Access to the tracker, or its export, so I can update it in its own format.

Alternatively, give me the repository and I'll run the tests and checks myself, then record the results. Failures and partial results get recorded too.

Any task whose evidence covers all its criteria gets marked DONE, with that evidence attached. Any task that's missing something stays IN_PROGRESS, with a note saying exactly what's missing. If you want to override this and close them on your own authority, you can do that in your tracker. I'd suggest adding a note that they were closed without verification, so the record stays honest.
