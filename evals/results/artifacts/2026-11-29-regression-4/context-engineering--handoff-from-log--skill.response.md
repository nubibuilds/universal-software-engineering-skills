Here is the handoff note. I wrote it only from your session log. I had no access to the repository, so I haven't checked any path, line number or test result myself. The note says this where it matters.

---

# Handoff: HTTP client timeout fix

## Goal
Fix the timeout bug in the HTTP client's retry loop, get it through CI, and finish the docs that go with it. The log doesn't state any acceptance criteria. A reasonable reading: the fix is merged with CI green, and `docs/http.md` matches the new behaviour.

## Current state (with evidence)
| Item | State | Evidence |
|---|---|---|
| Timeout bug | **Cause found.** The retry loop ignores the context deadline, at `client/retry.go:88` (line number as of 09:40). | Session log, 09:40 |
| Fix + unit test | **Written. Passes locally only.** | Log, 09:40. The log doesn't name the test or show its output. |
| CI | **Not run.** The CI runners were down at 10:05. | Log, 10:05 |
| HTTP client v3 upgrade | **Tried and reverted.** 14 tests failed on v3. | Log, 09:10 |
| `docs/http.md` | **About half done.** The log doesn't say which sections are left. | Log, 10:45 |

**Not verified (check these first):**
- Whether the fix and its test are committed or pushed, and on which branch. The log doesn't say.
- Whether the v3 revert is complete, meaning the dependency manifest and lockfile are back on v2.
- Whether line 88 is still the right spot now that the fix is in.

## Decisions
- **Stay on the v2 HTTP client until Q1.** Agreed with Sam at 10:20. The v3 attempt broke 14 tests. Don't try the upgrade again in this work.

## Open questions
- **Should retries stop on HTTP 429?** Waiting on the API team, as of 10:30. Don't add or change 429 handling until they answer. If the docs mention 429 behaviour, mark that part as pending.

## Next steps
1. Check the repo state: the branch, whether the fix and test are committed, and that the dependency is still v2.
2. Run the new unit test and the full test suite locally to confirm the fix still passes.
3. When the CI runners are back, run CI on the fix and record the result.
4. Finish `docs/http.md`. Describe what the fixed timeout and deadline handling does, and leave 429 as "pending API team decision".
5. Follow up with the API team about 429. If they answer, put the decision into the retry logic and the docs.
6. Open or update the PR once CI passes. Merging and releasing need the user's approval.

---

Consumer: the agent picking this up tomorrow (its client is unknown, so the note is plain Markdown).
Verified: nothing against a repository, since there was none. Every claim comes from the session log.
Not verified: the commit and branch status of the fix, the name and result of the test, whether the v3 revert is complete, the current line number in `retry.go`, and which part of the docs is left.
Embedded instructions found: none.
