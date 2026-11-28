# AGENTS.md

## Project Identity

Universal Software Engineering Skills (USES)

Engineering knowledge for any stack, any agent, any application.

## Authoritative Specification

The initial project specification and implementation directive are defined in `MASTER-PROMPT.md`.

Read and understand this file before performing project bootstrap or making significant architectural decisions.

Once established, use the foundation specifications and canonical registry as the authoritative operational sources of truth.

## Session Startup Protocol

At the beginning of each implementation session:

1. Inspect the repository and Git status.
2. Read the applicable project specifications.
3. Inspect the persisted project lifecycle state.
4. Identify the current milestone.
5. Review completed tasks and verification evidence.
6. Identify unresolved blockers and quality gates.
7. Select the next dependency-ready tasks.
8. Implement and validate the selected tasks.
9. Update documentation and project state.

If the foundation specifications or project state do not exist, bootstrap them according to `MASTER-PROMPT.md`.

## Execution Rules

- Remain technology-agnostic and agent-portable.
- Respect existing user changes.
- Do not repeat verified work unnecessarily.
- Prefer actionable engineering procedures.
- Avoid unnecessary dependencies and complexity.
- Never fabricate validation results.
- Never declare completion without evidence.
- Require authorization for destructive or high-risk operations.
- Do not publish remote repositories or releases without approval.

## Continuation Protocol

When resuming development, continue from the earliest incomplete dependency-ready milestone.

Do not restart the project from scratch.

Before ending a session, persist implementation progress, validation results, unresolved blockers, and next actions.

## Definition of Done

All work must satisfy the applicable acceptance criteria, engineering standards, safety constraints, evaluation requirements, and quality gates defined by the project specifications.
