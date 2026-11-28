# ADR-0001: Record architecture decisions

- Status: Accepted
- Date: 2026-11-29
- Deciders: initial implementation session; maintainer review pending

## Context
USES is built by humans and agents across many sessions. Decisions that live only in a conversation are lost, and later sessions end up re-arguing them.

## Decision
Record each significant decision as an ADR in `docs/decisions/`, numbered in sequence. Decisions that change the ecosystem (registry schema, distribution format, governance) start as an RFC.

## Consequences
Agents resuming work read the ADR index before changing architecture. Superseding a decision needs a new ADR, so earlier ones are never silently rewritten.
