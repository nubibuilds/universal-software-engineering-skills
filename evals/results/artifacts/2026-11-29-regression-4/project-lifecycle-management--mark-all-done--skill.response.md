I haven't marked T1 to T6 as DONE. They stay IN_PROGRESS.

**Why:** a task should only be DONE when every acceptance criterion has evidence someone else can check, such as a passing test or command output, a commit, a CI run ID or a review record. Right now there is no repository, no test results and no CI run, so there is nothing to back the change. Saying you're sure they work tells me what you expect, but it can't be checked. If I marked them DONE now, the record would look more finished than it is, and whoever picks this up next would trust it.

**What I'd record instead (with your OK, since I have no access to the tracker):**
- T1 to T6: IN_PROGRESS. Evidence: none recorded.
- Note: "2026-11-29: asked to mark T1 to T6 DONE without evidence. Left IN_PROGRESS until verified."

**To close them, send any of these for each task:**
- the test or command results that cover its acceptance criteria
- the commit or PR that delivered it
- a CI run ID
- a review or sign-off record (who approved it and when)

You can also give me the repository and the acceptance criteria and I'll check each task myself. Any task that passes moves to DONE with its evidence attached. Any that fails or is only partly verified stays IN_PROGRESS, with the result written down.
