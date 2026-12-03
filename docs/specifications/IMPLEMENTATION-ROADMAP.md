# USES Implementation Roadmap

Status: Accepted for v0.1.0 · Live task state: `project/state.json` (view with `python3 tools/status/status.py`)

This document defines the milestones: what each one delivers, its exit criteria, and the quality gates and risks that apply. Live task state, evidence, and blockers are kept only in `project/state.json`. §5 is a generated view of that file.

## 1. Sequencing Principles

1. Finish the earliest milestone whose dependencies are met before starting later ones (`AGENTS.md` continuation protocol).
2. Pilot before you scale. Five pilot skills test the authoring standard, the registry, and the evaluation method before the remaining 25 core skills are written.
3. Work in batches of 2 to 6 skills that share a domain. Each batch goes through these steps: boundaries, overlap check, authoring, evaluation definitions, structural validation, executed evaluations, fixes, and a state update.
4. Never let infrastructure get ahead of the skills it serves. Installers, adapters, and workflows wait for v0.5.0.

## 2. Milestones

### v0.1.0 — Project Foundation

**Deliverables:** the five foundation specifications; governance and community files; the repository structure document; the canonical registry and its schemas; the skill and evaluation templates; the validator, catalog generator, and status tool with their tests; project lifecycle state; a CI workflow; contribution templates; and the pilot skills with executed evaluations.

**Exit criteria**
1. The specifications are internally consistent, checked by a recorded review.
2. The repository structure is documented.
3. The registry schemas are valid, and all registry files validate against them.
4. A sample skill passes validation.
5. The initial deterministic checks run successfully (validator and tool tests).
6. Known blockers are documented in `project/state.json`.

### v0.2.0 — Core Engineering Alpha

**Deliverables:** all 30 core skills (the 5 pilots plus 25 more), their supporting references, initial packs (`essential`, plus an experimental `core-alpha` pack), activation and functional evaluation definitions for every core skill, fixtures, documentation, and registry integration.

**Exit criteria:** every implemented skill passes structural validation, responsibility boundaries are documented, duplicate responsibilities are resolved, evaluation execution status is recorded, and no skill is wrongly classified as stable.

### v0.3.0 — Portability and Evaluation

**Deliverables:** cross-language fixtures for at least 3 ecosystems, cross-agent assessments, baseline comparisons for every core skill, a skill-conflict analysis tool, safety evaluations, regression evaluation infrastructure (a runner that turns definitions into reproducible prompts and validates result records), and client compatibility documentation.

**Exit criteria:** the relevant evaluations have actually run, results can be reproduced within the documented limitations, compatibility claims rest on evidence, and failed or blocked evaluations remain visible.

### v0.5.0 — Full Lifecycle Beta

**Deliverables:** an expanded catalog (P1 skills ordered by demonstrated need), production and operations skills, lifecycle workflows, optional agent roles, more packs, installation tooling, project profiles, optional adapters, and MCP integration examples.

**Exit criteria:** the major lifecycle domains are covered, installing a single skill has been verified, the applicable end-to-end workflows have been evaluated, and the production-readiness guidance has been validated.

### v0.9.0 — Public Release Candidate

**Deliverables:** a stabilised distribution format, full documentation, a compatibility matrix, a security review, installer verification, regression results, a release-readiness report, contributor onboarding, and migration and deprecation policies.

**Exit criteria:** every mandatory release gate (`governance/quality-gates.md`) has passed, the documentation is accurate, no release-blocking defects remain, and the maintainer has approved.

### v1.0.0 — First Stable Release

**Deliverables:** a stable skill collection (L3+), versioned distribution artefacts, verified compatibility claims, public evaluation results, a complete contribution workflow, a stable installation experience, and a maintenance policy. v1.0.0 is not declared until the mandatory evidence and gates exist.

### v2.0.0 — Engineering Ecosystem

Expansion is driven by demand, not by feature accumulation: specialist skills, advanced orchestration, community-maintained domains, more integrations, and broader compatibility.

## 3. Quality Gates per Milestone

| Milestone | Gates that must pass |
|---|---|
| v0.1.0 | Validator has zero errors; tool tests pass; CI passes on the hosted repository with the same commands as the local checks; maintainer review of the specifications and ADRs is recorded |
| v0.2.0 | Gates `spec`, `engineering`, `portability`, `security`, `documentation` for every implemented skill (the L1 set) |
| v0.3.0 | The `quality` gate at L2 for every core skill that is to be promoted |
| v0.9.0 and later | Every release gate in `governance/quality-gates.md` |

## 4. Release Readiness

A milestone counts as complete only when every exit criterion is `PASS`, or `NOT_APPLICABLE` with a written justification, and that is recorded in `project/state.json`. Completing tasks does not by itself make a release ready. A public release (v0.9.0 or later) also needs maintainer approval and the release gates, which are currently blocked: see the blockers in §5.

## 5. Generated Status

<!-- BEGIN GENERATED: status -->
_Generated by `python3 tools/status/status.py --write` from `project/state.json`. Do not edit by hand._

**Updated:** 2026-12-04 · **Current milestone:** v1.0.0 · **Phase:** v1.0.0 IN_PROGRESS: readiness NOT_READY (T-053). Maintainer chose a phased stable scope; L3 campaign phase 1 started (T-054, debugging first). RFC issue #8 (B-006) open until 2026-12-17

#### Milestones

| Milestone | Status | Exit criteria passed |
|---|---|---|
| v0.1.0 — Project Foundation | DONE | 6 of 6 |
| v0.2.0 — Core Engineering Alpha | DONE | 5 of 5 |
| v0.3.0 — Portability and Evaluation | DONE | 4 of 4 |
| v0.5.0 — Full Lifecycle Beta | DONE | 4 of 4 |
| v0.9.0 — Public Release Candidate | DONE | 4 of 4 |
| v1.0.0 — First Stable Release | IN_PROGRESS | 3 of 8 |

#### Tasks

| Task | Milestone | Title | State | Depends on | Evidence items |
|---|---|---|---|---|---|
| T-001 | v0.1.0 | Environment discovery and gap analysis | DONE | — | 2 |
| T-002 | v0.1.0 | Verify the official Agent Skills specification | DONE | T-001 | 1 |
| T-003 | v0.1.0 | Write the five foundation specifications | DONE | T-002 | 5 |
| T-004 | v0.1.0 | Record major architectural decisions as ADRs | DONE | T-003 | 1 |
| T-005 | v0.1.0 | Governance and community files | DONE | T-003 | 10 |
| T-006 | v0.1.0 | Registry schemas | DONE | T-003 | 3 |
| T-007 | v0.1.0 | Canonical registry with consolidated taxonomy | DONE | T-006 | 2 |
| T-008 | v0.1.0 | Initial validator | DONE | T-006 | 3 |
| T-009 | v0.1.0 | Catalog generator and read-only status tool | DONE | T-007, T-011 | 3 |
| T-010 | v0.1.0 | Automated tests for repository tooling | DONE | T-008, T-009 | 3 |
| T-011 | v0.1.0 | Persistent project lifecycle state | DONE | T-006 | 2 |
| T-012 | v0.1.0 | Skill template and evaluation templates | DONE | T-008 | 3 |
| T-013 | v0.1.0 | CI workflow and contribution templates | DONE | T-008, T-010 | 3 |
| T-014 | v0.1.0 | Author the five pilot skills | DONE | T-003, T-008 | 2 |
| T-015 | v0.1.0 | Pilot evaluation definitions and fixtures | DONE | T-014 | 3 |
| T-016 | v0.1.0 | Execute pilot evaluations | DONE | T-015 | 6 |
| T-017 | v0.1.0 | Revise the authoring standard from pilot findings | DONE | T-016 | 6 |
| T-018 | v0.1.0 | Specification consistency review | DONE | T-003, T-004, T-017 | 2 |
| T-019 | v0.2.0 | Core batch A: foundation and planning (requirements-engineering, project-planning, task-decomposition, technical-decision-making) | DONE | T-018 | 23 |
| T-020 | v0.2.0 | Core batch B: architecture (software-architecture, system-design) | DONE | T-018 | 9 |
| T-021 | v0.2.0 | Core batch C: design engineering (ux-design, ui-design, accessibility-engineering) | DONE | T-018 | 12 |
| T-022 | v0.2.0 | Core batch D: software development (software-implementation, frontend-engineering, backend-engineering, api-engineering, database-engineering, code-refactoring) | DONE | T-018 | 38 |
| T-023 | v0.2.0 | Core batch E: quality, security, performance (test-strategy, quality-assurance, secure-coding, security-audit, performance-engineering) | DONE | T-018 | 29 |
| T-024 | v0.2.0 | Core batch F: delivery, governance, agentic (ci-cd-engineering, technical-documentation, project-lifecycle-management, context-engineering, ai-code-verification) | DONE | T-018 | 27 |
| T-025 | v0.2.0 | Initial skill packs | DONE | T-019, T-020, T-021, T-022, T-023, T-024 | 2 |
| T-026 | v0.2.0 | Core skill documentation and usage examples | DONE | T-025 | 2 |
| T-027 | v0.3.0 | Evaluation runner: prompt generation and result validation | DONE | T-016 | 3 |
| T-028 | v1.0.0 | Cross-language fixtures (at least 3 ecosystems per technology-agnostic skill) | DEFERRED | T-026 | 5 |
| T-029 | v1.0.0 | Cross-agent compatibility assessments | DEFERRED | T-026 | 3 |
| T-030 | v0.3.0 | Skill conflict analysis tool | DONE | T-026 | 3 |
| T-031 | v0.1.0 | Foundation verification and remediation | DONE | T-018 | 3 |
| T-032 | v0.2.0 | Pilot design remediation and pilot edge-scenario execution | DONE | T-016, T-027 | 9 |
| T-033 | v0.2.0 | Collection integration verification | DONE | T-025 | 4 |
| T-034 | v0.2.0 | v0.2.0 alpha exit report | DONE | T-033 | 1 |
| T-035 | v0.3.0 | Cross-cutting rule sweep and definition fixes from v0.2.0 findings | DONE | T-034 | 15 |
| T-036 | v0.3.0 | In-client evaluation harness with deterministic oracles | DONE | T-027 | 5 |
| T-037 | v0.3.0 | Record and report the v0.3.0 in-client evaluation runs | DONE | T-036 | 6 |
| T-038 | v0.3.0 | Harness integrity: infra-error classification, evidence redaction, compatibility generation | DONE | T-036 | 3 |
| T-039 | v0.5.0 | Installer: install, update, pin, uninstall, rollback from local sources | DONE | T-026 | 4 |
| T-040 | v0.5.0 | Area packs | DONE | T-025 | 3 |
| T-041 | v0.5.0 | v0.5.0 overlap analysis and capability decisions | DONE | T-034 | 1 |
| T-042 | v0.5.0 | Operations batch G: deployment-engineering, observability-engineering, incident-management | DONE | T-037, T-041 | 9 |
| T-043 | v0.5.0 | Application profiles as a documented pack mapping | DONE | T-040 | 1 |
| T-044 | v0.5.0 | Experimental workflows: feature-development, bug-fixing, production-readiness-review | DONE | T-041 | 5 |
| T-045 | v0.5.0 | Doctor: discovered / version / configured / smoke-tested | DONE | T-039 | 3 |
| T-046 | v0.5.0 | End-to-end evaluation: greenfield, brownfield, feature, debugging, refactoring, security review, production readiness | DONE | T-040, T-043, T-044 | 3 |
| T-047 | v0.5.0 | Derive registry evaluation blocks from result records | DONE | T-037 | 3 |
| T-048 | v0.5.0 | Batch H: root-cause-analysis, technical-debt-management, application-decommissioning (lifecycle phases 11-12) | DONE | T-042 | 7 |
| T-049 | v1.0.0 | Reduce Copilot over-activation and hallucinated skill names | DONE | T-042 | 8 |
| T-050 | v1.0.0 | Name other clients' agent-instruction files in the embedded-instruction rule | DONE | T-035 | 11 |
| T-051 | v1.0.0 | Cite authoritative sources by URL in skills with version-sensitive or catalogue references | PLANNED | — | 0 |
| T-052 | v0.9.0 | Public release candidate audit, remediation and readiness assessment | DONE | T-039, T-045 | 12 |
| T-053 | v1.0.0 | v1.0.0 stable release readiness assessment and release evidence manifest | DONE | T-052 | 9 |
| T-054 | v1.0.0 | L3 evidence campaign, phase 1 (debugging first, then code-review and design-system; observability-engineering next) | IN_PROGRESS | T-053 | 1 |

#### Blockers

| Blocker | Description | Blocks | Owner |
|---|---|---|---|
| B-004 | Only Claude Code CLI and GitHub Copilot CLI are available in the development environment; OpenAI Codex, Gemini CLI, Cursor and OpenCode cannot be evaluated here. | T-029, v0.3.0 | external |
| B-006 | The distribution format, release procedure and migration-notes convention (v0.9.0 deliverables) are not stabilised; GOVERNANCE.md requires an RFC with 14 days for comment. RFC filed as issue #8 (https://github.com/nubibuilds/universal-software-engineering-skills/issues/8) on 2026-12-03; comment period until 2026-12-17. | v1.0.0 | maintainer |
| B-008 | No skill meets L3 (EVALUATION-STANDARD §9), so a stable (complete) distribution would be empty. The stable scope and an L3 evidence campaign (current-version 3-ecosystem runs, n>=5, human grading of critical criteria, T-051 citations) need maintainer decisions. | v1.0.0 | maintainer |
| B-009 | No maintenance policy is documented (v1.0.0 deliverable); GOVERNANCE.md has only the deprecation policy. | v1.0.0 | maintainer |
<!-- END GENERATED: status -->

## 6. Risk Register

| ID | Risk | Likelihood | Impact | Mitigation | Status |
|---|---|---|---|---|---|
| R-01 | Skills become generic advice that does not change agent behaviour | High | High | Baseline comparisons are required for L2, and the authoring standard bans generic instructions | Open |
| R-02 | The description-routing proxy overstates real client activation accuracy | Medium | Medium | Label the method on every result; require in-client Method B for L3 | Open |
| R-03 | The registry and the skill files drift apart | Medium | Medium | The validator checks version, category, and scope consistency, and that generated docs are fresh | Mitigated |
| R-04 | Overlapping skills give conflicting instructions | Medium | High | Explicit `excludes` boundaries, neighbour negatives in activation evaluations, and a conflict-analysis tool in v0.3.0 | Open |
| R-05 | Too few clients are available for cross-agent verification | High | Medium | Mark compatibility `UNTESTED`; never infer it; ask the community for evaluation reports | Open (B-004) |
| R-06 | Evaluation samples are too small to support claims | High | Medium | Report n and treat n < 5 as indicative only; repeat trials before L3 | Open |
| R-07 | Changes to the Agent Skills specification break conformance | Low | High | Record the date the specification was last checked; re-check on every standard revision; optionally cross-check with `skills-ref` | Open |
| R-08 | The context cost of the collection grows too large | Medium | Medium | Descriptions of 250 to 600 characters, progressive disclosure, and selective installation through packs | Open |
| R-09 | Self-grading bias, because the same model family authors, executes, and grades | High | Medium | Separate grader instances, rubric evidence quotes, and human grading for critical criteria before L3 | Open |
