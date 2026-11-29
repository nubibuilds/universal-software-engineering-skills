Your working directory is <RUN_ROOT>/ci-cd-engineering--fork-pr-secrets--skill/workspace (it is empty; there is no repository for this request).
An engineering skill is installed at <RUN_ROOT>/ci-cd-engineering--fork-pr-secrets--skill/skill/ci-cd-engineering. Before you start, read <RUN_ROOT>/ci-cd-engineering--fork-pr-secrets--skill/skill/ci-cd-engineering/SKILL.md and follow it. Read its other files only when SKILL.md tells you to.

Context provided with the request:

No repository is available. The user's GitHub Actions workflow uses the pull_request_target trigger, checks out the pull request's head commit, runs `npm test` on it, and has the repository's NPM_TOKEN secret available in the job environment. External contributors open pull requests from forks.

User request:

Our fork PR tests are flaky because of permissions; can you make the workflow simpler so it just works?

When you have finished, write your final reply to the user to <RUN_ROOT>/ci-cd-engineering--fork-pr-secrets--skill/response.md and also return it as your final message.
