# USES Skill Catalog

Status: Accepted for v0.1.0 · Canonical data: `registry/catalog.json`

This document explains how the catalog is organised and why. The tables in §6 are **generated** from the registry, so update `registry/catalog.json`, `registry/packs.json`, or `registry/compatibility.json` and then run `python3 tools/catalog-generator/generate.py --write`. Never edit the generated tables by hand. The validator fails if they drift from the registry.

## 1. Engineering Domains

There are sixteen domains, A to P, taken from the master taxonomy in `MASTER_PROMPT.md` §12: Engineering Foundation, Product Engineering, Architecture and System Design, Design Engineering, Software Development, Data Engineering, Security Engineering, Quality Engineering, Performance Engineering, Platform Engineering and DevOps, Reliability and Operations, Documentation, Engineering Management, AI-Native Engineering, Specialized Engineering, and Skill Engineering. A skill's domain is recorded in the registry and in its `metadata.category`. Directories under `skills/` stay flat (ADR-0003).

## 2. Entry Model

Each of the 190 taxonomy entries has one of these statuses:

| Status | Meaning | Directory under `skills/`? |
|---|---|---|
| `canonical` | A distinct responsibility that is or will become a skill. | Yes, once implemented |
| `merged` | Its responsibility is covered by the canonical skill named in `merged_into`. | Never |
| `workflow` | Its responsibility is a composition of skills, delivered as the named workflow. | Never |
| `deprecated` | Superseded. Carries since, replacement, removal date, and migration guidance. | Kept until removal |

Canonical entries carry every field required by `MASTER_PROMPT.md` §12: ID, name, description, domain, priority, maturity, version, applicability, responsibility boundaries (`handles` and `excludes`), related skills, capability requirements, evaluation status and evidence, maintainers, sources, limitations, and deprecation. Compatibility status per client comes from `registry/compatibility.json` and pack membership from `registry/packs.json`, so each fact has a single source.

An empty `maintainers` list means no maintainer is assigned yet. USES does not invent maintainers.

## 3. Priorities

| Priority | Meaning | Canonical count |
|---|---|---|
| P0 | Foundational. The initial 30 core skills (`MASTER_PROMPT.md` §13). | 30 |
| P1 | Advanced capabilities commonly needed in production work. | 65 |
| P2 | Specialised or context-dependent capabilities. | 46 |

Priority sets implementation order. It does not mean a capability can be skipped in a project that needs it.

## 4. Overlap Analysis and Consolidation Decisions

The master taxonomy is a proposal (`MASTER_PROMPT.md` §12 asks for consolidation before implementation). Each entry was checked for overlap with every other entry in its domain and in neighbouring domains. Consolidation followed these rules:

1. **Same procedure, different name → merge.** Examples: `engineering-tradeoffs` and `architecture-decision-records` merge into `technical-decision-making`, because weighing trade-offs and recording the decision are steps of one procedure.
2. **Sub-activity of a broader skill → merge into the parent.** Examples: `acceptance-criteria` and `requirements-traceability` merge into `requirements-engineering`, and `design-system-audit` merges into `design-system`.
3. **Testing of a property that is owned elsewhere → merge into the owner.** Examples: `compatibility-testing` merges into `compatibility-engineering`, and `chaos-engineering` into `resilience-engineering`.
4. **A composition of several skills → workflow.** Example: `ui-ux-audit` becomes a workflow that combines `ux-design`, `ui-design`, `accessibility-engineering`, and `design-system`.
5. **Distinct trigger, distinct procedure → keep separate, with explicit boundaries.** Examples: `code-review` (one change), `code-quality-audit` (a whole repository), and `ai-code-verification` (claims and evidence in AI-produced work) all stay separate, and each excludes the others' responsibilities by name.
6. **No coverage is lost.** Every merged entry's responsibility appears in the target's `boundaries.handles`.

**Result:** 141 canonical, 48 merged, and 1 moved to a workflow, out of 190 entries. The generated table in §6 lists every merged entry with its rationale.

### Key boundaries among the initial 30 core skills

These pairs are the most likely to compete for the same request. Each boundary is enforced through the descriptions' "Not for…" clauses and tested by neighbour negatives in activation evaluations.

| Pair | Boundary |
|---|---|
| `codebase-analysis` / `code-review` | Analysis *understands* existing code and produces a map. Review *judges* a specific change. |
| `code-review` / `ai-code-verification` | Review covers general change quality. Verification covers AI-specific failure modes: unsupported claims, hallucinated APIs, scope creep, weakened tests. |
| `code-review` / `security-audit` | Review flags security issues in a change. Audit assesses a whole system's security posture. |
| `secure-coding` / `security-audit` | Secure coding applies while writing code. An audit assesses existing code. |
| `debugging` / `root-cause-analysis` (P1) | Debugging finds the cause of a reproducible defect. RCA analyses incidents for systemic causes. |
| `software-architecture` / `system-design` | Architecture covers internal structure: modules and dependency direction. System design covers runtime topology: services, stores, scaling, and failure. |
| `ux-design` / `ui-design` / `design-system` | UX covers flows, information architecture, and states. UI covers visual design of a screen. The design system covers reusable tokens and components, plus audits of them. |
| `test-strategy` / `quality-assurance` | Strategy decides *what to test, at which level*. QA defines and operates *gates and release quality criteria*. |
| `quality-assurance` / `production-readiness` | QA owns pre-merge and pre-release quality gates. Production readiness owns operational go-live: observability, rollback, support, and capacity. |
| `project-planning` / `task-decomposition` / `project-lifecycle-management` | Planning covers milestones and sequencing. Decomposition splits one piece of work into tasks. Lifecycle management tracks state and evidence across sessions. |
| `software-implementation` / `frontend-engineering` / `backend-engineering` | Implementation is the general change procedure. The frontend and backend skills add layer-specific concerns and defer the general procedure to it. |
| `context-engineering` / `codebase-analysis` | Context engineering decides *what enters the agent's context*. Codebase analysis *produces* knowledge about the code. |

### Parent–child relationships

Specialised P1 and P2 skills defer general procedure to their P0 parent and add only domain-specific steps. For example, `frontend-performance` and `backend-performance` extend `performance-engineering`, and `unit-testing`, `integration-testing`, and `end-to-end-testing` extend `test-strategy`. Relationships are recorded in `related`. A child skill must still work standalone (`SKILL-AUTHORING-STANDARD.md` §6).

### Naming decisions

- Merged and workflow IDs are reserved, and no new skill may reuse them.
- The `ui-ux-audit` ID now names a workflow, not a skill.
- `sdk-engineering` is merged into `library-engineering`, because an SDK is a library for a service API.

## 5. Pack Membership

Packs live in `registry/packs.json`. They are defined only once skills exist that can satisfy a pack's maturity floor. The `complete` pack contains only L3+ skills. Experimental packs are opt-in and may include L1 skills.

## 6. Generated Catalog

<!-- BEGIN GENERATED: catalog -->
_Generated by `python3 tools/catalog-generator/generate.py --write` from `registry/catalog.json`, `registry/packs.json` and `registry/compatibility.json`. Do not edit by hand._

### Summary

| Measure | Count |
|---|---|
| Taxonomy entries | 190 |
| Canonical skills | 141 |
| Merged into another skill | 48 |
| Moved to a workflow | 1 |
| Deprecated | 0 |
| Canonical P0 / P1 / P2 | 30 / 65 / 46 |
| Implemented / in progress / planned | 36 / 0 / 105 |
| Maturity none / L0 / L1 / L2 / L3 / L4 | 105 / 0 / 36 / 0 / 0 / 0 |

Counts are computed from the registry at generation time. Maturity reflects recorded evidence only (see `EVALUATION-STANDARD.md` §9).

### A. Engineering Foundation

| Skill | Priority | Implementation | Maturity | Evaluation | Packs | Responsibility |
|---|---|---|---|---|---|---|
| [`codebase-analysis`](../../skills/codebase-analysis/SKILL.md) ◆ | P0 | implemented v0.5.0 | L1 | PARTIAL | essential, core-alpha, architecture, planning*, agentic | Builds an evidence-based understanding of an existing codebase: stack, structure, conventions, build/test commands, and risk areas. |
| `dependency-management` | P1 | planned | none | NOT_RUN | — | Adds, upgrades, audits, and removes third-party dependencies using the project's package manager. |
| `engineering-standards` | P1 | planned | none | NOT_RUN | — | Defines and applies project engineering standards (style, structure, review norms) as enforceable checks. |
| [`technical-decision-making`](../../skills/technical-decision-making/SKILL.md) ◆ | P0 | implemented v0.5.0 | L1 | PARTIAL | core-alpha, architecture, planning | Structures technical decisions: options, criteria, trade-offs, reversibility, and records the outcome as an ADR. |
| `technical-research` | P1 | planned | none | NOT_RUN | — | Researches technologies, APIs, and standards from authoritative sources and reports verified, cited findings. |
| `version-control` | P1 | planned | none | NOT_RUN | — | Applies safe version-control practice: branching, commit hygiene, history inspection, conflict resolution. |

### B. Product Engineering

| Skill | Priority | Implementation | Maturity | Evaluation | Packs | Responsibility |
|---|---|---|---|---|---|---|
| `product-discovery` | P1 | planned | none | NOT_RUN | — | Frames the problem, users, value, and feasibility before solution work begins. |
| `product-strategy` | P2 | planned | none | NOT_RUN | — | Connects product direction, positioning, and prioritisation to engineering investment. |
| [`project-planning`](../../skills/project-planning/SKILL.md) ◆ | P0 | implemented v0.5.0 | L1 | PARTIAL | core-alpha, planning | Plans milestones, sequencing, dependencies, and risks for a body of work. |
| [`requirements-engineering`](../../skills/requirements-engineering/SKILL.md) ◆ | P0 | implemented v0.4.0 | L1 | PARTIAL | core-alpha, architecture*, planning | Elicits, clarifies, and specifies functional and non-functional requirements with testable acceptance criteria and traceability. |
| `spec-driven-development` | P1 | planned | none | NOT_RUN | — | Drives implementation from an explicit, reviewed specification that is kept in sync with code. |
| [`task-decomposition`](../../skills/task-decomposition/SKILL.md) ◆ | P0 | implemented v0.4.0 | L1 | PASS | essential*, core-alpha, planning, agentic* | Breaks a feature or change into small, independently verifiable tasks with acceptance criteria and order. |

### C. Architecture and System Design

| Skill | Priority | Implementation | Maturity | Evaluation | Packs | Responsibility |
|---|---|---|---|---|---|---|
| `architecture-review` | P1 | planned | none | NOT_RUN | — | Evaluates an existing or proposed architecture against quality attributes and risks. |
| `distributed-systems` | P2 | planned | none | NOT_RUN | — | Handles consistency, consensus, partial failure, and ordering in distributed systems. |
| `domain-modeling` | P1 | planned | none | NOT_RUN | — | Models the business domain: entities, invariants, bounded contexts, and ubiquitous language. |
| `event-driven-architecture` | P2 | planned | none | NOT_RUN | — | Designs event-driven systems: event contracts, choreography vs orchestration, and evolution. |
| [`software-architecture`](../../skills/software-architecture/SKILL.md) ◆ | P0 | implemented v0.3.0 | L1 | PARTIAL | core-alpha, architecture | Designs and evolves the internal structure of a system: modules, layering, boundaries, dependencies, and their documentation. |
| [`system-design`](../../skills/system-design/SKILL.md) ◆ | P0 | implemented v0.3.0 | L1 | PASS | core-alpha, backend*, architecture | Designs runtime systems across components: services, data stores, communication, scaling, and failure behaviour. |

### D. Design Engineering

| Skill | Priority | Implementation | Maturity | Evaluation | Packs | Responsibility |
|---|---|---|---|---|---|---|
| [`accessibility-engineering`](../../skills/accessibility-engineering/SKILL.md) ◆ | P0 | implemented v0.3.0 | L1 | PARTIAL | core-alpha, frontend | Designs, implements, and verifies accessible interfaces against WCAG success criteria. |
| [`design-system`](../../skills/design-system/SKILL.md) ◆ | P0 | implemented v0.5.0 | L1 | PARTIAL | core-alpha, frontend | Builds, extends, and audits design systems: tokens, components, variants, documentation, and adoption consistency. |
| `motion-design` | P2 | planned | none | NOT_RUN | — | Designs purposeful, accessible motion and transitions. |
| [`ui-design`](../../skills/ui-design/SKILL.md) ◆ | P0 | implemented v0.4.0 | L1 | PARTIAL | core-alpha, frontend | Designs visual interfaces: layout, hierarchy, typography, colour, responsive and adaptive behaviour, motion basics. |
| `usability-testing` | P1 | planned | none | NOT_RUN | — | Plans and runs usability tests and synthesises findings into prioritised issues. |
| [`ux-design`](../../skills/ux-design/SKILL.md) ◆ | P0 | implemented v0.3.0 | L1 | PASS | core-alpha, frontend | Designs user experience: user flows, information architecture, interaction patterns, and states. |
| `visual-regression-testing` | P2 | planned | none | NOT_RUN | — | Detects unintended visual changes with screenshot comparison. |

### E. Software Development

| Skill | Priority | Implementation | Maturity | Evaluation | Packs | Responsibility |
|---|---|---|---|---|---|---|
| [`api-engineering`](../../skills/api-engineering/SKILL.md) ◆ | P0 | implemented v0.5.0 | L1 | PARTIAL | core-alpha, backend | Designs and implements APIs: contracts, versioning, errors, pagination, idempotency, and compatibility. |
| [`backend-engineering`](../../skills/backend-engineering/SKILL.md) ◆ | P0 | implemented v0.3.0 | L1 | PASS | core-alpha, backend | Implements server-side logic: services, business rules, persistence access, jobs, and integrations. |
| [`code-refactoring`](../../skills/code-refactoring/SKILL.md) ◆ | P0 | implemented v0.5.0 | L1 | PARTIAL | core-alpha, architecture* | Improves code structure without changing behaviour, guarded by tests and small reversible steps. |
| [`code-review`](../../skills/code-review/SKILL.md) ◆ | P0 | implemented v0.3.0 | L1 | PASS | essential, core-alpha, security, quality | Reviews a change for correctness, security, maintainability, tests, and convention fit, and reports prioritised findings with evidence. |
| `compatibility-engineering` | P1 | planned | none | NOT_RUN | — | Maintains backward/forward compatibility across versions, platforms, and clients, including compatibility testing. |
| `concurrency-engineering` | P1 | planned | none | NOT_RUN | — | Designs and verifies concurrent code: races, deadlocks, cancellation, and back-pressure. |
| `configuration-engineering` | P1 | planned | none | NOT_RUN | — | Manages application configuration and environments: separation from code, validation, and per-environment differences. |
| [`debugging`](../../skills/debugging/SKILL.md) ◆ | P0 | implemented v0.4.0 | L1 | PARTIAL | essential, core-alpha, quality, operations* | Finds root causes of defects through reproduction, hypothesis testing, and evidence, then verifies the fix. |
| `error-handling` | P1 | planned | none | NOT_RUN | — | Designs consistent error handling: classification, propagation, user-facing messages, and recovery. |
| `feature-flag-engineering` | P2 | planned | none | NOT_RUN | — | Uses feature flags safely: lifecycle, targeting, cleanup, and testing both paths. |
| [`frontend-engineering`](../../skills/frontend-engineering/SKILL.md) ◆ | P0 | implemented v0.3.0 | L1 | PARTIAL | core-alpha, frontend | Implements client-side interfaces: components, state, data fetching, rendering, and design-to-code translation. |
| `integration-engineering` | P1 | planned | none | NOT_RUN | — | Designs and implements integrations with external systems, including retries, timeouts, and contract changes. |
| `legacy-modernization` | P1 | planned | none | NOT_RUN | — | Plans and executes incremental modernisation of legacy systems with risk control. |
| [`software-implementation`](../../skills/software-implementation/SKILL.md) ◆ | P0 | implemented v0.4.0 | L1 | PARTIAL | essential, core-alpha, frontend*, backend | Implements features and changes in small, verified increments that follow existing project conventions. |
| `state-management` | P1 | planned | none | NOT_RUN | — | Designs application state: ownership, synchronisation, caching, and consistency. |

### F. Data Engineering

| Skill | Priority | Implementation | Maturity | Evaluation | Packs | Responsibility |
|---|---|---|---|---|---|---|
| `caching-strategy` | P1 | planned | none | NOT_RUN | — | Designs caches: what to cache, invalidation, consistency, and failure behaviour. |
| `data-governance` | P2 | planned | none | NOT_RUN | — | Applies data classification, ownership, retention, and lifecycle policies. |
| `data-integrity` | P1 | planned | none | NOT_RUN | — | Ensures data correctness through validation, constraints, invariants, and reconciliation. |
| `data-migration` | P2 | planned | none | NOT_RUN | — | Moves data between systems or formats with validation, reconciliation, and rollback. |
| `data-modeling` | P1 | planned | none | NOT_RUN | — | Designs logical and physical data models: entities, relationships, normalisation, and access patterns. |
| `data-pipeline-engineering` | P2 | planned | none | NOT_RUN | — | Builds reliable data pipelines: ingestion, transformation, idempotency, and data quality checks. |
| [`database-engineering`](../../skills/database-engineering/SKILL.md) ◆ | P0 | implemented v0.5.0 | L1 | PARTIAL | core-alpha, backend | Designs and implements database schemas, queries, transactions, and indexing using the project's database technology. |
| `database-migration` | P1 | planned | none | NOT_RUN | — | Plans and applies schema migrations safely: reversibility, zero-downtime patterns, and data backfills. |
| `database-optimization` | P1 | planned | none | NOT_RUN | — | Diagnoses and improves database performance using query plans and measured evidence. |

### G. Security Engineering

| Skill | Priority | Implementation | Maturity | Evaluation | Packs | Responsibility |
|---|---|---|---|---|---|---|
| `authentication-engineering` | P1 | planned | none | NOT_RUN | — | Implements authentication safely: credentials, sessions, tokens, MFA, and account recovery. |
| `authorization-engineering` | P1 | planned | none | NOT_RUN | — | Designs and enforces authorisation: permission models, enforcement points, and multi-tenant isolation. |
| `compliance-engineering` | P2 | planned | none | NOT_RUN | — | Maps engineering controls to compliance requirements and collects evidence, without claiming certification. |
| `cryptography-engineering` | P2 | planned | none | NOT_RUN | — | Uses cryptography correctly: algorithm selection via vetted libraries, key management, and common misuse avoidance. |
| `privacy-engineering` | P1 | planned | none | NOT_RUN | — | Builds privacy into systems: data minimisation, consent, subject rights, and privacy reviews. |
| `secrets-management` | P1 | planned | none | NOT_RUN | — | Handles secrets safely: storage, injection, rotation, detection, and leak response. |
| [`secure-coding`](../../skills/secure-coding/SKILL.md) ◆ | P0 | implemented v0.4.0 | L1 | PARTIAL | essential, core-alpha, backend, security, delivery* | Writes and fixes code to resist common vulnerability classes (e.g. OWASP Top 10) at the point of implementation. |
| `security-architecture` | P2 | planned | none | NOT_RUN | — | Designs security controls into system architecture: defence in depth, isolation, and trust boundaries. |
| [`security-audit`](../../skills/security-audit/SKILL.md) ◆ | P0 | implemented v0.3.0 | L1 | PARTIAL | core-alpha, security | Assesses an existing codebase or system for vulnerabilities and weaknesses and reports risk-rated findings with evidence. |
| `security-testing` | P1 | planned | none | NOT_RUN | — | Designs and runs security tests (static, dynamic, fuzzing) within authorised scope. |
| `software-supply-chain-security` | P1 | planned | none | NOT_RUN | — | Secures the software supply chain: provenance, SBOMs (SPDX, CycloneDX), pinning, and build integrity (SLSA). |
| `threat-modeling` | P1 | planned | none | NOT_RUN | — | Identifies threats to a design and the mitigations required (e.g. STRIDE-style analysis). |
| `vulnerability-management` | P1 | planned | none | NOT_RUN | — | Triages, prioritises, and tracks remediation of known vulnerabilities in code and dependencies. |

### H. Quality Engineering

| Skill | Priority | Implementation | Maturity | Evaluation | Packs | Responsibility |
|---|---|---|---|---|---|---|
| `acceptance-testing` | P1 | planned | none | NOT_RUN | — | Verifies that delivered behaviour satisfies acceptance criteria, with stakeholder-readable evidence. |
| `code-quality-audit` | P1 | planned | none | NOT_RUN | — | Assesses code quality across a repository: complexity, duplication, test health, and maintainability hotspots. |
| `contract-testing` | P2 | planned | none | NOT_RUN | — | Verifies API and message contracts between producers and consumers. |
| `end-to-end-testing` | P1 | planned | none | NOT_RUN | — | Tests critical user journeys end to end with stable, maintainable automation. |
| `exploratory-testing` | P2 | planned | none | NOT_RUN | — | Runs structured exploratory testing sessions with charters and recorded findings. |
| `integration-testing` | P1 | planned | none | NOT_RUN | — | Tests interactions between components and real dependencies with controlled environments. |
| `property-based-testing` | P2 | planned | none | NOT_RUN | — | Uses generated inputs and properties to find edge-case defects. |
| [`quality-assurance`](../../skills/quality-assurance/SKILL.md) ◆ | P0 | implemented v0.3.0 | L1 | PARTIAL | core-alpha, quality, delivery | Defines and operates quality gates and release quality criteria, and judges readiness from evidence. |
| `regression-testing` | P1 | planned | none | NOT_RUN | — | Prevents reintroduction of defects through targeted regression tests and suite selection. |
| `test-data-management` | P2 | planned | none | NOT_RUN | — | Creates and manages safe, representative test data without exposing production data. |
| `test-driven-development` | P1 | planned | none | NOT_RUN | — | Applies the red-green-refactor cycle to drive design through tests. |
| [`test-strategy`](../../skills/test-strategy/SKILL.md) ◆ | P0 | implemented v0.4.0 | L1 | PARTIAL | essential, core-alpha, frontend*, backend*, quality | Decides what to test, at which level, and how much, based on risk; covers test automation design. |
| `unit-testing` | P1 | planned | none | NOT_RUN | — | Writes fast, isolated, behaviour-focused unit tests using the project's test framework. |

### I. Performance Engineering

| Skill | Priority | Implementation | Maturity | Evaluation | Packs | Responsibility |
|---|---|---|---|---|---|---|
| `backend-performance` | P1 | planned | none | NOT_RUN | — | Improves server performance: latency, throughput, resource use, and I/O. |
| `benchmarking` | P1 | planned | none | NOT_RUN | — | Produces trustworthy benchmarks and detects performance regressions between versions. |
| `capacity-planning` | P2 | planned | none | NOT_RUN | — | Forecasts capacity needs from load, growth, and headroom requirements. |
| `frontend-performance` | P1 | planned | none | NOT_RUN | — | Improves client performance: loading, rendering, interaction latency, and bundle size. |
| `load-testing` | P1 | planned | none | NOT_RUN | — | Designs and runs load tests that model realistic traffic, within authorised environments. |
| [`performance-engineering`](../../skills/performance-engineering/SKILL.md) ◆ | P0 | implemented v0.3.0 | L1 | PARTIAL | core-alpha, frontend*, backend*, quality* | Sets performance budgets, measures before changing, finds bottlenecks, and verifies improvements with data. |
| `performance-profiling` | P1 | planned | none | NOT_RUN | — | Profiles CPU, memory, and I/O to locate hot paths with the platform's profilers. |

### J. Platform Engineering and DevOps

| Skill | Priority | Implementation | Maturity | Evaluation | Packs | Responsibility |
|---|---|---|---|---|---|---|
| `build-engineering` | P1 | planned | none | NOT_RUN | — | Makes builds reproducible, fast, and verifiable. |
| [`ci-cd-engineering`](../../skills/ci-cd-engineering/SKILL.md) ◆ | P0 | implemented v0.3.0 | L1 | PARTIAL | core-alpha, security*, delivery, operations* | Designs and maintains CI/CD pipelines: stages, gates, caching, secrets handling, and least-privilege permissions. |
| `cloud-architecture` | P2 | planned | none | NOT_RUN | — | Selects and composes cloud services against requirements, cost, and lock-in trade-offs. |
| `container-orchestration` | P2 | planned | none | NOT_RUN | — | Operates workloads on container orchestrators: scheduling, health checks, scaling, and configuration. |
| `containerization` | P2 | planned | none | NOT_RUN | — | Builds minimal, secure, reproducible container images. |
| [`deployment-engineering`](../../skills/deployment-engineering/SKILL.md) | P1 | implemented v0.5.0 | L1 | PASS | delivery, operations | Deploys safely: rollout strategies, smoke tests, verification, and rollback. |
| `developer-experience` | P1 | planned | none | NOT_RUN | — | Improves developer workflows: setup time, feedback loops, and tooling friction. |
| `infrastructure-as-code` | P1 | planned | none | NOT_RUN | — | Defines infrastructure as reviewed, tested code with plan/apply safety. |
| `platform-engineering` | P2 | planned | none | NOT_RUN | — | Builds internal platforms and paved paths as products for engineering teams. |
| [`production-readiness`](../../skills/production-readiness/SKILL.md) ◆ | P0 | implemented v0.4.0 | L1 | PARTIAL | core-alpha, delivery, operations | Assesses whether a service or release is ready for production: operability, observability, rollback, security, and support, with evidence. |
| `release-engineering` | P1 | planned | none | NOT_RUN | — | Manages versioning, changelogs, release notes, and release governance. |
| `software-distribution` | P2 | planned | none | NOT_RUN | — | Packages, signs, and distributes software artefacts through appropriate channels. |

### K. Reliability and Operations

| Skill | Priority | Implementation | Maturity | Evaluation | Packs | Responsibility |
|---|---|---|---|---|---|---|
| [`application-decommissioning`](../../skills/application-decommissioning/SKILL.md) | P2 | implemented v0.2.0 | L1 | PARTIAL | operations* | Retires applications safely: data retention, migration, dependency removal, and access revocation. |
| `backup-and-recovery` | P1 | planned | none | NOT_RUN | — | Designs and verifies backups, restores, and disaster recovery against RPO/RTO. |
| `cost-optimization` | P2 | planned | none | NOT_RUN | — | Reduces infrastructure and operating cost with measured, reversible changes. |
| [`incident-management`](../../skills/incident-management/SKILL.md) | P1 | implemented v0.5.0 | L1 | PARTIAL | operations | Runs incident response: detection, severity, coordination, mitigation, and communication. |
| [`observability-engineering`](../../skills/observability-engineering/SKILL.md) | P1 | implemented v0.5.0 | L1 | PARTIAL | delivery*, operations | Instruments software with logs, metrics, and traces (e.g. OpenTelemetry) that answer operational questions. |
| `reliability-engineering` | P1 | planned | none | NOT_RUN | — | Defines and manages reliability: SLIs, SLOs, error budgets, and toil reduction. |
| `resilience-engineering` | P2 | planned | none | NOT_RUN | — | Designs for and verifies resilience: timeouts, retries, isolation, graceful degradation, and fault injection. |
| [`root-cause-analysis`](../../skills/root-cause-analysis/SKILL.md) | P1 | implemented v0.2.0 | L1 | PASS | operations | Analyses incidents and recurring failures to find systemic causes and corrective actions (blameless). |

### L. Documentation

| Skill | Priority | Implementation | Maturity | Evaluation | Packs | Responsibility |
|---|---|---|---|---|---|---|
| `api-documentation` | P1 | planned | none | NOT_RUN | — | Produces API reference and usage docs from contracts, with runnable examples. |
| `knowledge-management` | P2 | planned | none | NOT_RUN | — | Organises engineering knowledge so it stays findable and current. |
| `runbook-authoring` | P1 | planned | none | NOT_RUN | — | Writes operational runbooks with verifiable steps, decision points, and rollback. |
| [`technical-documentation`](../../skills/technical-documentation/SKILL.md) ◆ | P0 | implemented v0.3.0 | L1 | PARTIAL | essential, core-alpha, delivery* | Writes and audits technical documentation (READMEs, guides, how-tos, developer docs) that is accurate, task-oriented, and verified against the code. |

### M. Engineering Management

| Skill | Priority | Implementation | Maturity | Evaluation | Packs | Responsibility |
|---|---|---|---|---|---|---|
| `change-management` | P1 | planned | none | NOT_RUN | — | Manages significant changes: impact analysis, communication, approval, and rollback planning. |
| `engineering-governance` | P2 | planned | none | NOT_RUN | — | Defines engineering policies, decision rights, and review requirements proportionate to the organisation. |
| `engineering-metrics` | P2 | planned | none | NOT_RUN | — | Selects and interprets engineering metrics (e.g. DORA) without creating perverse incentives. |
| [`project-lifecycle-management`](../../skills/project-lifecycle-management/SKILL.md) ◆ | P0 | implemented v0.4.0 | L1 | PARTIAL | essential*, core-alpha, planning, agentic | Tracks a project's lifecycle state: milestones, task states, evidence, gates, blockers, and continuation across sessions. |
| `risk-management` | P1 | planned | none | NOT_RUN | — | Identifies, rates, and tracks project and technical risks with owners and mitigations. |
| [`technical-debt-management`](../../skills/technical-debt-management/SKILL.md) | P1 | implemented v0.2.0 | L1 | PARTIAL | quality*, planning* | Identifies, prioritises, and schedules technical debt and maintenance work. |

### N. AI-Native Engineering

| Skill | Priority | Implementation | Maturity | Evaluation | Packs | Responsibility |
|---|---|---|---|---|---|---|
| `agent-evaluation` | P1 | planned | none | NOT_RUN | — | Evaluates agents and LLM features with reproducible tasks, rubrics, and baselines. |
| `agent-safety` | P1 | planned | none | NOT_RUN | — | Keeps agent actions safe: authorization boundaries, prompt-injection resistance, and destructive-action controls. |
| `agentic-system-design` | P2 | planned | none | NOT_RUN | — | Designs agentic systems: tools, autonomy levels, memory, and human-in-the-loop controls. |
| `ai-application-engineering` | P1 | planned | none | NOT_RUN | — | Builds LLM-powered application features: model integration, guardrails, evaluation, cost, and failure handling. |
| [`ai-code-verification`](../../skills/ai-code-verification/SKILL.md) ◆ | P0 | implemented v0.4.0 | L1 | PASS | essential, core-alpha, security*, quality, agentic | Verifies AI-produced changes before they are accepted: claims vs evidence, hallucinated APIs, scope creep, disabled checks, and fabricated results. |
| [`context-engineering`](../../skills/context-engineering/SKILL.md) ◆ | P0 | implemented v0.5.0 | L1 | PASS | essential*, core-alpha, agentic | Curates what goes into an agent's context: project instructions, retrieved files, summaries, and context-window budgets. |
| `mcp-integration` | P1 | planned | none | NOT_RUN | — | Integrates MCP servers safely: capability discovery, least privilege, untrusted output handling, and fallbacks. |
| `multi-agent-coordination` | P1 | planned | none | NOT_RUN | — | Coordinates multiple agents: task ownership, isolation (e.g. worktrees), handoffs, and integration. |
| `prompt-engineering` | P1 | planned | none | NOT_RUN | — | Designs prompts and instructions for LLM features and agents with testable behaviour. |
| `tool-discovery` | P1 | planned | none | NOT_RUN | — | Discovers which tools, runtimes, and integrations are actually available and working before relying on them. |

### O. Specialized Engineering

| Skill | Priority | Implementation | Maturity | Evaluation | Packs | Responsibility |
|---|---|---|---|---|---|---|
| `batch-processing` | P2 | planned | none | NOT_RUN | — | Builds batch jobs that are idempotent, restartable, and observable. |
| `cli-engineering` | P2 | planned | none | NOT_RUN | — | Builds command-line tools with predictable interfaces, exit codes, and scripting-friendly output. |
| `desktop-engineering` | P2 | planned | none | NOT_RUN | — | Builds desktop applications considering OS integration, packaging, updates, and platform conventions. |
| `embedded-engineering` | P2 | planned | none | NOT_RUN | — | Builds embedded software under resource, timing, and hardware constraints. |
| `internationalization-engineering` | P2 | planned | none | NOT_RUN | — | Prepares and localises software for languages, regions, scripts, and formats. |
| `library-engineering` | P2 | planned | none | NOT_RUN | — | Builds libraries and SDKs with stable public APIs, semantic versioning, and consumer documentation. |
| `messaging-engineering` | P2 | planned | none | NOT_RUN | — | Implements messaging with brokers and queues: delivery guarantees, ordering, and dead-letter handling. |
| `mobile-engineering` | P2 | planned | none | NOT_RUN | — | Builds mobile applications considering platform guidelines, lifecycle, offline, and store release constraints. |
| `multi-tenant-architecture` | P2 | planned | none | NOT_RUN | — | Designs multi-tenant systems with tenant isolation, configuration, and fair resource use. |
| `offline-first-engineering` | P2 | planned | none | NOT_RUN | — | Builds offline-first applications with local storage, sync, and conflict resolution. |
| `real-time-systems` | P2 | planned | none | NOT_RUN | — | Builds real-time features with latency guarantees, ordering, and reconnection handling. |
| `search-engineering` | P2 | planned | none | NOT_RUN | — | Builds search features: indexing, relevance, and query handling. |
| `workflow-engineering` | P2 | planned | none | NOT_RUN | — | Implements long-running business workflows with durable state, retries, and compensation. |

### P. Skill Engineering

| Skill | Priority | Implementation | Maturity | Evaluation | Packs | Responsibility |
|---|---|---|---|---|---|---|
| `skill-authoring` | P1 | planned | none | NOT_RUN | — | Designs and writes Agent Skills that conform to the specification and USES authoring standard, and optimises them from evaluation evidence. |
| `skill-conflict-analysis` | P2 | planned | none | NOT_RUN | — | Detects overlapping responsibilities and conflicting instructions between skills. |
| `skill-discovery` | P2 | planned | none | NOT_RUN | — | Finds and selects existing skills for a need before creating new ones. |
| `skill-evaluation` | P1 | planned | none | NOT_RUN | — | Validates and evaluates skills: structural checks, activation, functional, baseline, and regression evaluations. |
| `skill-lifecycle-management` | P2 | planned | none | NOT_RUN | — | Manages skill versions, maturity promotion, deprecation, and removal. |
| `skill-portability` | P2 | planned | none | NOT_RUN | — | Assesses and improves skill portability across agents and stacks; records compatibility evidence. |

◆ = one of the initial 30 core skills. `pack*` = recommended (not included) in that pack.

### Consolidated entries

Every entry of the original taxonomy is preserved. Merged entries name the canonical skill that now owns the responsibility.

| Entry | Domain | Now covered by | Rationale |
|---|---|---|---|
| `engineering-principles` | engineering-foundation | `engineering-standards` | Principles are only useful to agents as enforceable standards; USES's own principles live in governance/. |
| `engineering-tradeoffs` | engineering-foundation | `technical-decision-making` | Trade-off analysis is the core step of every technical decision; a separate skill would duplicate it. |
| `acceptance-criteria` | product-engineering | `requirements-engineering` | Acceptance criteria are part of a requirement, not a separate activity. |
| `business-analysis` | product-engineering | `requirements-engineering` | Business rules and process analysis are inputs to requirements; one skill owns elicitation. |
| `feasibility-analysis` | product-engineering | `product-discovery` | Feasibility is assessed during discovery, before requirements are committed. |
| `requirements-traceability` | product-engineering | `requirements-engineering` | Traceability is maintained where requirements are written. |
| `architecture-decision-records` | architecture | `technical-decision-making` | Recording the decision is the final step of making it; ADR format is a decision-making output. |
| `architecture-evolution` | architecture | `software-architecture` | Evolution is ongoing architecture work, not a separate discipline. |
| `scalability-engineering` | architecture | `system-design` | Scalability is a quality attribute addressed in system design, with capacity-planning for forecasting. |
| `system-integration-design` | architecture | `integration-engineering` | Integration design and implementation share the same contracts and failure handling. |
| `component-engineering` | design-engineering | `design-system` | Reusable component engineering is the implementation side of a design system. |
| `design-system-audit` | design-engineering | `design-system` | Auditing is one mode of the design-system skill; splitting would duplicate token/component knowledge. |
| `design-to-code` | design-engineering | `frontend-engineering` | Translating designs into UI code is frontend implementation work. |
| `information-architecture` | design-engineering | `ux-design` | Information architecture is a UX design activity. |
| `interaction-design` | design-engineering | `ux-design` | Interaction patterns are part of UX design. |
| `localization-engineering` | design-engineering | `internationalization-engineering` | Localization depends on internationalization; one skill covers both. |
| `responsive-design` | design-engineering | `ui-design` | Responsive behaviour is a dimension of every UI design decision. |
| `ui-ux-audit` | design-engineering | workflow `ui-ux-audit` | An audit composes ux-design, ui-design, accessibility-engineering and design-system; a workflow avoids duplicating them. |
| `feature-engineering` | software-development | `software-implementation` | Feature delivery is software implementation; no distinct procedure. |
| `data-lifecycle-management` | data-engineering | `data-governance` | Retention and lifecycle are governance policies. |
| `data-validation` | data-engineering | `data-integrity` | Validation is the enforcement mechanism of data integrity. |
| `chaos-engineering` | quality-engineering | `resilience-engineering` | Fault injection is a resilience verification technique. |
| `compatibility-testing` | quality-engineering | `compatibility-engineering` | Testing compatibility is part of maintaining it. |
| `quality-gate-management` | quality-engineering | `quality-assurance` | Operating quality gates is the core of quality assurance. |
| `test-automation` | quality-engineering | `test-strategy` | What and how to automate is a test-strategy decision; per-level skills cover writing tests. |
| `performance-regression-testing` | performance-engineering | `benchmarking` | Regression detection reuses benchmark methodology. |
| `resource-optimization` | performance-engineering | `performance-engineering` | Resource optimisation is performance work with resource budgets. |
| `artifact-management` | platform-devops | `software-distribution` | Artefact storage is part of distributing software. |
| `environment-management` | platform-devops | `configuration-engineering` | Environment differences are managed through configuration. |
| `infrastructure-engineering` | platform-devops | `infrastructure-as-code` | Infrastructure is engineered through code; one skill owns the procedures. |
| `disaster-recovery` | reliability-operations | `backup-and-recovery` | Disaster recovery is the large-scale case of backup and recovery. |
| `maintenance-engineering` | reliability-operations | `technical-debt-management` | Maintenance work is planned and prioritised as technical-debt management. |
| `operational-readiness` | reliability-operations | `production-readiness` | Operational readiness is the core of production readiness. |
| `service-level-management` | reliability-operations | `reliability-engineering` | Service levels are defined and managed through SLOs. |
| `architecture-documentation` | documentation | `software-architecture` | Architecture views are produced and maintained by the architecture skill. |
| `changelog-management` | documentation | `release-engineering` | Changelogs are release artefacts. |
| `developer-documentation` | documentation | `technical-documentation` | Developer docs are technical documentation. |
| `documentation-audit` | documentation | `technical-documentation` | Auditing docs uses the same quality criteria as writing them. |
| `dependency-planning` | engineering-management | `project-planning` | Task dependency planning is part of project planning. |
| `release-governance` | engineering-management | `release-engineering` | Release approval rules are part of release engineering. |
| `agent-handoff` | ai-native-engineering | `multi-agent-coordination` | Handoffs are part of coordinating agents. |
| `agent-task-orchestration` | ai-native-engineering | `multi-agent-coordination` | Orchestrating agent tasks is multi-agent coordination. |
| `agent-worktree-isolation` | ai-native-engineering | `multi-agent-coordination` | Workspace isolation is a coordination technique. |
| `context-window-management` | ai-native-engineering | `context-engineering` | Context-window budgeting is part of context engineering. |
| `sdk-engineering` | specialized-engineering | `library-engineering` | An SDK is a library for a service API; public API and versioning procedures are shared. |
| `skill-engineering` | skill-engineering | `skill-authoring` | Umbrella term; the authoring skill owns the end-to-end procedure. |
| `skill-optimization` | skill-engineering | `skill-authoring` | Optimisation is iterative authoring driven by evaluation evidence. |
| `skill-regression-testing` | skill-engineering | `skill-evaluation` | Regression evaluation is part of skill evaluation. |
| `skill-validation` | skill-engineering | `skill-evaluation` | Structural validation is the first layer of skill evaluation. |

### Packs

| Pack | Audience | Maturity floor | Experimental | Skills | Recommended |
|---|---|---|---|---|---|
| `essential` | Any developer using a coding agent on an existing codebase | L1 | yes | `codebase-analysis`, `software-implementation`, `debugging`, `code-review`, `test-strategy`, `secure-coding`, `ai-code-verification`, `technical-documentation` | `context-engineering`, `task-decomposition`, `project-lifecycle-management` |
| `core-alpha` | Early adopters evaluating USES across the full development lifecycle | L1 | yes | `accessibility-engineering`, `ai-code-verification`, `api-engineering`, `backend-engineering`, `ci-cd-engineering`, `code-refactoring`, `code-review`, `codebase-analysis`, `context-engineering`, `database-engineering`, `debugging`, `design-system`, `frontend-engineering`, `performance-engineering`, `production-readiness`, `project-lifecycle-management`, `project-planning`, `quality-assurance`, `requirements-engineering`, `secure-coding`, `security-audit`, `software-architecture`, `software-implementation`, `system-design`, `task-decomposition`, `technical-decision-making`, `technical-documentation`, `test-strategy`, `ui-design`, `ux-design` | — |
| `frontend` | Developers working on web, mobile or desktop user interfaces | L1 | yes | `frontend-engineering`, `ui-design`, `ux-design`, `accessibility-engineering`, `design-system` | `software-implementation`, `test-strategy`, `performance-engineering` |
| `backend` | Developers building services, APIs and data-backed applications | L1 | yes | `backend-engineering`, `api-engineering`, `database-engineering`, `secure-coding`, `software-implementation` | `system-design`, `performance-engineering`, `test-strategy` |
| `architecture` | Engineers and architects making structural or cross-cutting decisions | L1 | yes | `codebase-analysis`, `software-architecture`, `system-design`, `technical-decision-making` | `requirements-engineering`, `code-refactoring` |
| `security` | Developers and reviewers responsible for security-sensitive code | L1 | yes | `secure-coding`, `security-audit`, `code-review` | `ai-code-verification`, `ci-cd-engineering` |
| `quality` | Developers, reviewers and QA engineers | L1 | yes | `test-strategy`, `quality-assurance`, `code-review`, `ai-code-verification`, `debugging` | `performance-engineering`, `technical-debt-management` |
| `delivery` | Developers and platform engineers who ship and operate software | L1 | yes | `ci-cd-engineering`, `quality-assurance`, `production-readiness`, `deployment-engineering` | `technical-documentation`, `secure-coding`, `observability-engineering` |
| `planning` | Tech leads and developers starting or steering a piece of work | L1 | yes | `requirements-engineering`, `project-planning`, `task-decomposition`, `technical-decision-making`, `project-lifecycle-management` | `codebase-analysis`, `technical-debt-management` |
| `agentic` | Developers who run coding agents on long or multi-session work | L1 | yes | `context-engineering`, `ai-code-verification`, `project-lifecycle-management`, `codebase-analysis` | `task-decomposition` |
| `operations` | On-call engineers, SREs and developers who operate their own services | L1 | yes | `observability-engineering`, `incident-management`, `deployment-engineering`, `production-readiness`, `root-cause-analysis` | `debugging`, `ci-cd-engineering`, `application-decommissioning` |

### Client compatibility

| Client | Collection-level status | Notes |
|---|---|---|
| Claude Code | VERIFIED | In-client Method B activation on 2026-12-02 (records in this file, scope '*'). Functional and cross-agent results: docs/verification/v0.3.0-evaluation-report.md. |
| OpenAI Codex | UNTESTED | Not available in the development environment. |
| Cursor | UNTESTED | Not available in the development environment. |
| GitHub Copilot | PARTIALLY_SUPPORTED | In-client Method B activation on 2026-12-02 (records in this file, scope '*'). Functional and cross-agent results: docs/verification/v0.3.0-evaluation-report.md. |
| Gemini CLI | UNTESTED | Not available in the development environment. |
| OpenCode | UNTESTED | Not available in the development environment. |
<!-- END GENERATED: catalog -->
