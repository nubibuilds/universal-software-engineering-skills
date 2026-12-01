# Workflow: feature-development

**Trigger.** A request to add or change behaviour, such as "add …", "support …", "let users …", or a ticket or specification.

**Purpose.** Build the requested behaviour to the project's conventions, with clear acceptance criteria, tests that prove it, and no unrequested scope.

**Applicability.** Features in an existing codebase. For a new project, run the planning and architecture steps in full. For a pure bug, use [bug-fixing](bug-fixing.md).

**Preconditions.** You can read the code and run its tests, and the requester is available to answer questions about requirements.

**Inputs.**
- the request or specification
- any constraints: deadline, compatibility, performance, security
- the repository

## Relevant skills

`codebase-analysis`, `requirements-engineering`, `task-decomposition`, `software-architecture`, `api-engineering`, `software-implementation`, `frontend-engineering`, `backend-engineering`, `database-engineering`, `secure-coding`, `test-strategy`, `code-review`, `ai-code-verification`, `technical-documentation`

## Sequence

1. **Orient** (`codebase-analysis`). Learn the conventions, commands, and the modules the feature touches.
2. **Clarify** (`requirements-engineering`). Write testable acceptance criteria, including the error and edge cases.
   - Decision: if a requirement is ambiguous and the answer changes the design, ask before building. Otherwise, state your assumption and continue.
3. **Plan** (`task-decomposition`). Break the work into independently verifiable tasks.
   - Decision: if the feature changes module boundaries or a public contract, run `software-architecture` or `api-engineering` first.
4. **Implement** (`software-implementation`, plus `frontend-engineering`, `backend-engineering` or `database-engineering` for the layer involved). Do one task at a time, following the project's conventions and reusing its helpers.
   - Decision: for new input paths, authentication, authorisation or secrets, apply `secure-coding`.
   - Decision: a schema change that is destructive or must run without downtime needs approval first.
5. **Test** (`test-strategy`). Each acceptance criterion has a test at the right level, and the full suite passes.
6. **Review** (`code-review`, and `ai-code-verification` for agent-produced work). Check scope, conventions, and that every claim is backed by evidence.
7. **Document** (`technical-documentation`). Update user- or developer-facing documentation where behaviour changed.

## Parallelization

After step 3, tasks with no shared files or contracts can be implemented in parallel, for example on separate branches or worktrees. Each must have one owner. Integrate them before step 5's full-suite run.

## Human approval

Approval is needed before:
- new dependencies
- public API or schema changes that break existing clients
- data migrations
- anything that deploys

## Failure recovery

- If a task fails its tests, fix it or revert it before starting the next one.
- If the plan proves wrong, return to step 3 and say what changed.
- Never weaken a test to make a step pass.

## Quality gates and modes

| Mode | Gates |
|---|---|
| Lightweight | Steps 1, 4, 5 and 6, briefly. For example, a small, well-specified change in familiar code |
| Standard | All steps |
| High-assurance | All steps, plus a `security-audit` of the changed area, an independent reviewer, and approval before merging |

## Outputs and completion evidence

- the acceptance criteria and the test that covers each one
- the diff, limited to the requested scope
- the full suite result
- documentation changes
- assumptions and open questions, listed explicitly
