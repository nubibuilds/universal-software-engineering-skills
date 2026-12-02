# USES Project Specification

Status: Accepted for v0.1.0 · Owner: project maintainers · Source directive: `MASTER_PROMPT.md`

This specification is the operational source of truth for what Universal Software Engineering Skills (USES) is, what it must do, and how success is judged. Where it differs from `MASTER_PROMPT.md`, the difference is recorded in an ADR under `docs/decisions/`.

## 1. Identity

| Field | Value |
|---|---|
| Name | Universal Software Engineering Skills |
| Short name | USES |
| Repository name | `universal-software-engineering-skills` |
| Type | Open-source Agent Skills collection |
| License | Apache-2.0 |
| Skill format | Agent Skills open standard (https://agentskills.io/specification) |
| Versioning | Semantic Versioning 2.0.0 |
| Governance | Maintainer-led, evolving toward community governance (`GOVERNANCE.md`) |
| Contribution | Issues, pull requests, RFCs, DCO sign-off (`CONTRIBUTING.md`) |
| Distribution | Individual skills, packs, complete collection |

Tagline: *Engineering knowledge for any stack, any agent, any application.*

**Mission.** Make disciplined, reliable, production-oriented software engineering practices accessible to every developer and AI coding agent, regardless of technology stack.

**Vision.** A trusted, reusable, community-driven engineering knowledge collection that measurably improves the quality, reliability, maintainability, and accountability of AI-assisted software development.

## 2. Objectives

USES helps AI agents *practise software engineering*, not merely write code. It must:

1. Provide reusable engineering capabilities across the whole lifecycle (discovery → retirement).
2. Stay independent of languages, frameworks, agents, and vendors.
3. Adapt to each project's existing architecture and conventions.
4. Improve correctness, security, accessibility, performance, and reliability of agent work.
5. Require evidence before work is declared complete.
6. Allow selective installation of one skill, a pack, or the whole collection.
7. Measure skill effectiveness against a no-skill baseline.
8. Work for greenfield and brownfield projects, individuals and teams.
9. Be maintainable by an open-source community.

## 3. Target Audience

Individual developers, engineering teams, startups, enterprises, and the AI coding agents they use. Documentation must be usable by developers of varied experience; skills must be usable by agents without human explanation.

## 4. Scope

**In scope:** Agent Skills; engineering procedures and decision frameworks; lifecycle workflows; engineering templates; skill installation, discovery, validation, and evaluation; optional technology, client, and MCP adapters; skill packs; compatibility documentation; governance and contribution infrastructure; project lifecycle tracking for this repository.

**Non-goals:** a proprietary agent, IDE, application framework, or mandatory cloud platform; replacing project-management platforms or language toolchains; requiring proprietary MCP servers or paid AI services; enforcing a single architecture, methodology, or stack; mandatory telemetry; publishing repositories or releases without authorization.

Sequencing rule: **collection first, ecosystem later.** Orchestration, installers, and adapters are built only after the skills they serve exist and are evaluated.

## 5. Architecture

Five layers, each with one responsibility:

| Layer | Contents | Location |
|---|---|---|
| 01 Governance | Principles, safety rules, quality gates, definitions of done, contribution rules | `governance/`, `docs/specifications/`, top-level policy files |
| 02 Workflows | Optional sequences that compose skills | `workflows/` (from v0.5.0) |
| 03 Skills | Independent, technology-agnostic Agent Skills — **the product** | `skills/<skill-id>/` |
| 04 Adapters | Optional language, framework, platform, and client adaptations | `adapters/` (from v0.5.0) |
| 05 Tools | Validator, generators, status, evaluation runner, installer | `tools/` |

Component vocabulary: rules constrain; skills hold knowledge and procedures; agents (roles) hold responsibilities; workflows hold sequences; scripts are deterministic; hooks respond to events; MCP provides tool access; adapters isolate environment-specific behaviour; evaluations measure; profiles describe applicability.

Canonical sources of truth (one per fact — see ADR-0003):

| Fact | Canonical source | Derived views |
|---|---|---|
| Skill taxonomy, status, maturity, boundaries | `registry/catalog.json` | Generated tables in `docs/specifications/SKILL-CATALOG.md` |
| Skill instructions and version | `skills/<id>/SKILL.md` | Registry `version` must match (validator-enforced) |
| Pack membership | `registry/packs.json` | Catalog tables |
| Agent compatibility evidence | `registry/compatibility.json` | Catalog tables |
| Project tasks, gates, blockers | `project/state.json` | `tools/status/status.py` output; generated section of `IMPLEMENTATION-ROADMAP.md` |
| Evaluation evidence | `evals/results/*.json` | State and catalog reference result IDs |

The repository layout is described in `docs/architecture/repository-structure.md`. Directories are created only when they hold real content.

## 6. Engineering Principles

Every component follows the non-negotiable principles in `MASTER_PROMPT.md` §05. In operational form:

- **Technology-agnostic, stack-aware.** Skills discover the project's stack before acting and name no mandatory language, framework, database, runtime, or provider. Specialist skills and adapters are the only exceptions and are labelled as such.
- **Agent- and tool-portable.** Core skills use only capabilities common to Agent Skills clients (read files, run commands when permitted). No mandatory client paths, MCP servers, or proprietary features.
- **Modular, composable, standalone.** One responsibility per skill; a skill copied alone still works; related skills are recommendations, never silent dependencies.
- **Evidence-based.** Every material conclusion cites observable evidence or is labelled an assumption.
- **Adaptive.** Procedures scale with project size and risk (lightweight / standard / high-assurance).
- **Non-destructive, human-in-the-loop.** Irreversible or high-risk actions require explicit authorization.
- **Privacy-first.** No requirement to transmit code, credentials, or data externally.
- **Progressive disclosure.** `SKILL.md` stays concise; detail goes to references loaded on demand.
- **Evaluatable.** Stable skills have measurable criteria and reproducible evaluations.
- **Minimal dependencies.** Skills need nothing beyond an Agent Skills client; repository tooling needs only Python 3 standard library (ADR-0002).

## 7. Distribution Model

- **Individual skill:** copy `skills/<id>/` into the client's skills location. No other file is required (Standalone principle).
- **Pack:** a named list of canonical skill IDs in `registry/packs.json`. Packs never copy skill files.
- **Complete collection:** the `complete` pack, which contains only skills at maturity L3 (Stable) or above. Experimental skills require explicit opt-in.
- Installation is by copy, or with `tools/installer/install.py` from a local clone (v0.5.0). See `docs/getting-started/installation.md`. Updated 2026-12-03: the v0.5.0 installer replaced the earlier "deferred to v0.5.0" note.

## 8. Compatibility Strategy

- Target clients: Claude Code, OpenAI Codex, Cursor, GitHub Copilot, Gemini CLI, OpenCode, and other Agent Skills-compatible clients.
- Status vocabulary: `UNTESTED`, `DOCUMENTED` (vendor documentation states support, not executed by us), `PARTIALLY_SUPPORTED`, `VERIFIED` (executed by us, with recorded evidence), `UNSUPPORTED`.
- Every non-`UNTESTED` record must include client version, platform, verification date, capabilities, limitations, and evidence (schema-enforced).
- Similar file formats are never treated as proof of compatibility.
- Client-specific install paths are kept in one place: the verified project-scope paths in `tools/installer/install.py` (`CLIENT_DIRS`), documented in `docs/getting-started/installation.md`. `adapters/` was deferred in v0.5.0 (`docs/verification/v0.5.0-lifecycle-design.md` §3). Updated 2026-12-03.

## 9. Functional Requirements

| ID | Requirement |
|---|---|
| FR-01 | Each skill is a directory containing a `SKILL.md` that conforms to the Agent Skills specification. |
| FR-02 | A machine-readable registry lists every catalog entry with the fields required by `registry/schemas/catalog.schema.json`. |
| FR-03 | A validator checks skills, registry, packs, compatibility records, evaluation records, project state, links, and generated documents, and exits non-zero on any error. |
| FR-04 | Human-readable catalog tables are generated from the registry, and the validator detects when they are stale. |
| FR-05 | Packs reference canonical skill IDs only; the `complete` pack contains only Stable-or-better skills. |
| FR-06 | Evaluation definitions and executed results are stored separately; results use the states PASS, FAIL, PARTIAL, BLOCKED, NOT_RUN, NOT_APPLICABLE. |
| FR-07 | Project state is machine-readable, schema-validated, and reportable by a read-only status command. |
| FR-08 | A skill template lets contributors create a new skill that passes structural validation after renaming. |
| FR-09 | CI runs all deterministic checks on every pull request with least-privilege permissions and no secrets. |
| FR-10 | Contribution, security, conduct, support, and governance policies are documented. |

## 10. Non-Functional Requirements

| ID | Requirement | Measure |
|---|---|---|
| NFR-01 Portability | Repository tooling runs on any OS with Python ≥ 3.10 and no third-party packages. | Validator runs with `python3 -I` in a clean interpreter. |
| NFR-02 Context efficiency | `SKILL.md` ≤ 500 lines; body target ≤ 5,000 tokens (approx. 20,000 characters); description ≤ 1,024 characters. | Validator error on hard limits; warning on body size. |
| NFR-03 Determinism | Validator and generators produce identical output for identical input. | Re-running `--check` after `--write` reports no diff. |
| NFR-04 Security | No secrets in the repository; CI has read-only token permissions; third-party actions are pinned by commit SHA. | Validator secret scan; workflow review. |
| NFR-05 Accessibility | Documentation uses plain language, descriptive link text, and tables with header rows. | Documentation gate review. |
| NFR-06 Maintainability | Each fact has one canonical source; generated views are checked for staleness. | Validator `generated-docs` check. |

## 11. Acceptance Criteria (project-level)

1. All five foundation specifications exist under `docs/specifications/` and do not contradict each other (verified by review recorded in project state).
2. Registry schemas are valid and all registry files validate against them.
3. At least one sample skill passes structural validation.
4. Deterministic checks run successfully locally, and the CI workflow invokes the same commands.
5. Known blockers are recorded in `project/state.json`.

Milestone-specific criteria are in `IMPLEMENTATION-ROADMAP.md`.

## 12. Constraints

- Follow the current official Agent Skills specification; record the date it was last checked (see `SKILL-AUTHORING-STANDARD.md` §1).
- No invented maintainers, copyright holders, contact addresses, references, or results.
- No publication of repositories, tags, packages, or releases without maintainer approval.
- Do not reproduce protected standards verbatim; cite them.
- AI behaviour varies across models and runs; no claim of deterministic behavioural compatibility is made.

## 13. Risks

The live risk register is in `IMPLEMENTATION-ROADMAP.md` §6.

## 14. Success Metrics

Primary metrics, in priority order: activation accuracy and false-activation rate; task success rate and improvement over baseline; safety pass rate; regression pass rate; cross-stack and cross-agent pass rates; context consumption; time to first successful use; installation reliability; documentation completeness.

Explicitly **not** optimized: number of skills, files, or lines; stars; unverified compatibility counts.
