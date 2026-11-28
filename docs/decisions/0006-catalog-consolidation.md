# ADR-0006: Consolidate the master taxonomy before implementation

- Status: Accepted
- Date: 2026-11-29
- Deciders: initial implementation session; maintainer review pending

## Context
The master taxonomy has 190 entries, and many overlap (for example `engineering-tradeoffs` and `technical-decision-making`, or `disaster-recovery` and `backup-and-recovery`). Implementing all of them as separate skills would duplicate instructions and confuse activation.

## Decision
Apply the consolidation rules in `SKILL-CATALOG.md` §4. The result is 141 canonical skills, 48 merged entries, and 1 entry moved to a workflow. Every entry stays in the registry with a status, so coverage and naming history are kept. Merged and workflow IDs are reserved.

## Consequences
- The 30 core skills keep their original IDs and become exactly the P0 set.
- If a merged responsibility later proves to need its own procedure, it can be split out again through an RFC and a new ADR.
