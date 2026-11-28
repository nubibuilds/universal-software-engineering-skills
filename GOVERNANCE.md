# Governance

## Current model: maintainer-led

USES is currently maintainer-led. The project owner holds final decision authority over scope, releases, and the acceptance of contributions. No other maintainers have been appointed yet, and none are listed until they actually accept the role.

## Roles

| Role | Responsibilities | How appointed |
|---|---|---|
| Project owner | Vision, final decisions, release approval, security response | Founder |
| Maintainer (future) | Review and merge, triage, uphold the quality gates | Nominated by the owner after sustained, high-quality contributions |
| Domain maintainer (future) | Owns skills in one or more catalog domains | Nominated by maintainers |
| Reviewer (future) | Reviews pull requests in an area, without merge rights | Self-nominated, then confirmed by maintainers |
| Release maintainer (future) | Runs the release checklist and gates | Appointed by the owner |
| Security maintainer (future) | Handles private vulnerability reports | Appointed by the owner |
| Contributor | Anyone who opens an issue or pull request | — |

## Decision-making

- **Routine changes** (skill improvements, fixes, documentation) need one maintainer approval and passing gates.
- **Architectural decisions** are recorded as ADRs (`docs/decisions/`).
- **Significant ecosystem changes** (registry schema, distribution format, governance, removing a skill) need an RFC with at least 14 days for comment, then a decision recorded by the owner.
- **Releases** need the release gates in `governance/quality-gates.md` and recorded owner approval.

## Deprecation policy

When a skill is deprecated:

1. Set its registry status to `deprecated`, with `since`, `replacement`, `removal`, and `migration` filled in.
2. Announce it in `CHANGELOG.md` under **Deprecated**.
3. Keep it for at least **one minor release, and at least 90 days**, before removal.
4. Remove it only in a later release, and record the removal under **Removed**.
5. Keep its ID reserved permanently, so it is never reused for a different responsibility.

Breaking changes are never silent. Each one needs a changelog entry and migration notes.

## Evolving the governance

The project intends to move toward community governance as contributors join. Changes to this document go through the RFC process.
