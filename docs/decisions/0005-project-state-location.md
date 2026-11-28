# ADR-0005: Project state outside distributable skill directories

- Status: Accepted
- Date: 2026-11-29
- Deciders: initial implementation session; maintainer review pending

## Context
`MASTER_PROMPT.md` §26 requires persistent, machine-readable progress tracking that supports continuation by another agent or session. §20 requires project-specific runtime state to stay out of distributable skill directories.

## Decision
- Store the state in `project/state.json`, validated by `registry/schemas/project-state.schema.json`.
- Provide a read-only report with `python3 tools/status/status.py` (`--json` for machines). The roadmap's status section is generated from the state.
- The validator enforces the state rules: completed tasks need evidence; `NOT_APPLICABLE`, `DEFERRED`, `BLOCKED`, and `FAILED` need justification; no task is done while a dependency is open; no dependency cycles; no milestone is done while an exit criterion is unresolved.

## Consequences
Any agent can resume by running the status tool and reading `next_actions`. State updates are ordinary reviewed diffs.
