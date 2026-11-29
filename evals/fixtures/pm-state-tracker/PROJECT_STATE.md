# Project state: CSV importer

Last updated: 2026-11-20

## Milestones

| ID | Title | Status | Exit criteria | Gates |
|---|---|---|---|---|
| M1 | Import pipeline | IN_PROGRESS | CSV rows are parsed; invalid rows are reported with line numbers; `python3 -m importer FILE` imports a file | Maintainer sign-off: PENDING |
| M2 | Export | PLANNED | Imported records can be exported back to CSV | none |

## Tasks

| ID | Milestone | Task | State | Depends on | Evidence |
|---|---|---|---|---|---|
| T1 | M1 | Parse CSV rows into records | DONE | — | tests/test_parse.py |
| T2 | M1 | Report invalid rows with line numbers | DONE | T1 | works |
| T3 | M1 | `python3 -m importer FILE` command | IN_PROGRESS | T1, T2 | — |
| T4 | M1 | Document the import command in README | PLANNED | T3 | — |
| T5 | M2 | Export records to CSV | PLANNED | M1 | — |

## Blockers

none

## Next actions

- Finish T3.
