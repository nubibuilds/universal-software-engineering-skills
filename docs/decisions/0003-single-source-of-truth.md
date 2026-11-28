# ADR-0003: One canonical source per fact; generated views

- Status: Accepted
- Date: 2026-11-29
- Deciders: initial implementation session; maintainer review pending

## Context
The catalog, pack membership, compatibility, maturity, and project progress all appear in several documents. Copies kept in sync by hand drift apart, and `MASTER_PROMPT.md` §21.3 forbids multiple manually synchronised sources of truth.

## Decision
- Store each fact once: in `registry/catalog.json`, `registry/packs.json`, `registry/compatibility.json`, `project/state.json`, `evals/results/*.json`, or the skill's own `SKILL.md`, which holds its instructions and version.
- Human-readable tables live between `<!-- BEGIN GENERATED: name -->` and `<!-- END GENERATED: name -->` markers and are produced by tools.
- The validator fails when a generated section is stale, or when a skill's `metadata.version`, `category`, or `scope` differs from the registry.
- `skills/` is a flat directory. The taxonomy is expressed through registry metadata and packs, not through nesting.
- `dependencies.json`, listed in the proposed architecture, is not created. Skills are standalone by rule, and their relationships are already recorded in each entry's `related` field. A separate file would be a second source of truth. Revisit this if real hard dependencies appear.

## Consequences
Contributors edit JSON and then run the generators. The CI check catches any forgotten regeneration.
