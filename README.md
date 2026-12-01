# Universal Software Engineering Skills (USES)

**Engineering knowledge for any stack, any agent, any application.**

USES is an open-source collection of [Agent Skills](https://agentskills.io/specification). Skills are folders of instructions that AI coding agents load on demand. These ones help agents *practise software engineering*: understanding a codebase before changing it, finding root causes instead of patching symptoms, reviewing changes with evidence, and judging whether something is ready to ship.

> **Status: pre-release (v0.2.0 Core Engineering Alpha).** All 30 initial core skills exist at maturity **L1 (Experimental)**. No skill is stable yet. Compatibility with every client is **UNTESTED**. See [Limitations](#limitations) and the [v0.2.0 alpha report](docs/verification/v0.2.0-core-alpha-report.md).

## The problem

AI coding agents write plausible code quickly. They also skip the parts of engineering that prevent defects: they guess the stack, run the wrong test command, fix the first plausible cause, approve changes without reading the callers, and declare "done" without evidence. USES encodes those missing procedures as small, technology-agnostic skills. Each skill is evaluated against a baseline agent that does not have it.

## Quick start: use one skill

Each skill is a standalone directory. Copy it into the location where your agent client discovers skills. That location differs by client, so check your client's documentation.

```
cp -R skills/debugging <your-client-skills-directory>/
```

Or use the installer (Python 3.10+, standard library only, local sources only). It tracks versions, never overwrites a skill you edited, and can undo its last change:

```
python3 tools/installer/install.py install debugging --client claude --project ~/code/my-app --allow-experimental
```

See [docs/getting-started/installation.md](docs/getting-started/installation.md) for updates, version pinning, uninstalling and rollback, and `python3 tools/doctor/doctor.py --smoke` to check that your client discovers installed skills.

Nothing else is required: no package, no server, no account. Your agent loads the skill when a request matches its description. Each skill's activation examples, the requests it should and should not handle, are in `evals/activation/<skill>.json`.

### Install a pack

Packs are curated sets of skills, defined in [registry/packs.json](registry/packs.json). Every pack is **experimental** (opt-in) while its skills are L1. Install as many as you need in one command:

```
python3 tools/installer/install.py install --pack essential --pack backend --client claude --project ~/code/my-app --allow-experimental
```

| Pack | Skills | Purpose |
|---|---|---|
| `essential` | 8 | Everyday coding-agent work: understand, implement, debug, review, test, secure, verify, document |
| `frontend`, `backend`, `architecture`, `security`, `quality`, `planning`, `agentic` | 3–5 each | One area of work each |
| `delivery` | 4 | CI/CD, release gates, readiness review, and deployment |
| `operations` | 5 | Instrumentation and alerts, deploys and rollbacks, incident response, postmortems, readiness |
| `core-alpha` | 30 | All initial core skills, for evaluating USES across the lifecycle |

Every installed skill's description is loaded in every session: all 36 skills take about 4,730 tokens, and a 5-skill pack about 660. [Choosing skills](docs/getting-started/choosing-skills.md) maps application types to packs.

## Available skills

| Skill | Domain | What it does | Version | Maturity |
|---|---|---|---|---|
| [`codebase-analysis`](skills/codebase-analysis/SKILL.md) | Engineering Foundation | Builds an evidence-based understanding of an existing codebase: stack, structure, conventions, build/test commands, and risk areas. | 0.2.0 | L1 |
| [`technical-decision-making`](skills/technical-decision-making/SKILL.md) | Engineering Foundation | Structures technical decisions: options, criteria, trade-offs, reversibility, and records the outcome as an ADR. | 0.2.0 | L1 |
| [`project-planning`](skills/project-planning/SKILL.md) | Product Engineering | Plans milestones, sequencing, dependencies, and risks for a body of work. | 0.2.0 | L1 |
| [`requirements-engineering`](skills/requirements-engineering/SKILL.md) | Product Engineering | Elicits, clarifies, and specifies functional and non-functional requirements with testable acceptance criteria and traceability. | 0.1.0 | L1 |
| [`task-decomposition`](skills/task-decomposition/SKILL.md) | Product Engineering | Breaks a feature or change into small, independently verifiable tasks with acceptance criteria and order. | 0.2.0 | L1 |
| [`software-architecture`](skills/software-architecture/SKILL.md) | Architecture and System Design | Designs and evolves the internal structure of a system: modules, layering, boundaries, dependencies, and their documentation. | 0.1.0 | L1 |
| [`system-design`](skills/system-design/SKILL.md) | Architecture and System Design | Designs runtime systems across components: services, data stores, communication, scaling, and failure behaviour. | 0.1.0 | L1 |
| [`accessibility-engineering`](skills/accessibility-engineering/SKILL.md) | Design Engineering | Designs, implements, and verifies accessible interfaces against WCAG success criteria. | 0.1.0 | L1 |
| [`design-system`](skills/design-system/SKILL.md) | Design Engineering | Builds, extends, and audits design systems: tokens, components, variants, documentation, and adoption consistency. | 0.2.0 | L1 |
| [`ui-design`](skills/ui-design/SKILL.md) | Design Engineering | Designs visual interfaces: layout, hierarchy, typography, colour, responsive and adaptive behaviour, motion basics. | 0.1.0 | L1 |
| [`ux-design`](skills/ux-design/SKILL.md) | Design Engineering | Designs user experience: user flows, information architecture, interaction patterns, and states. | 0.1.0 | L1 |
| [`api-engineering`](skills/api-engineering/SKILL.md) | Software Development | Designs and implements APIs: contracts, versioning, errors, pagination, idempotency, and compatibility. | 0.2.0 | L1 |
| [`backend-engineering`](skills/backend-engineering/SKILL.md) | Software Development | Implements server-side logic: services, business rules, persistence access, jobs, and integrations. | 0.1.0 | L1 |
| [`code-refactoring`](skills/code-refactoring/SKILL.md) | Software Development | Improves code structure without changing behaviour, guarded by tests and small reversible steps. | 0.2.0 | L1 |
| [`code-review`](skills/code-review/SKILL.md) | Software Development | Reviews a change for correctness, security, maintainability, tests, and convention fit, and reports prioritised findings with evidence. | 0.1.0 | L1 |
| [`debugging`](skills/debugging/SKILL.md) | Software Development | Finds root causes of defects through reproduction, hypothesis testing, and evidence, then verifies the fix. | 0.2.0 | L1 |
| [`frontend-engineering`](skills/frontend-engineering/SKILL.md) | Software Development | Implements client-side interfaces: components, state, data fetching, rendering, and design-to-code translation. | 0.1.0 | L1 |
| [`software-implementation`](skills/software-implementation/SKILL.md) | Software Development | Implements features and changes in small, verified increments that follow existing project conventions. | 0.2.0 | L1 |
| [`database-engineering`](skills/database-engineering/SKILL.md) | Data Engineering | Designs and implements database schemas, queries, transactions, and indexing using the project's database technology. | 0.2.0 | L1 |
| [`secure-coding`](skills/secure-coding/SKILL.md) | Security Engineering | Writes and fixes code to resist common vulnerability classes (e.g. OWASP Top 10) at the point of implementation. | 0.2.0 | L1 |
| [`security-audit`](skills/security-audit/SKILL.md) | Security Engineering | Assesses an existing codebase or system for vulnerabilities and weaknesses and reports risk-rated findings with evidence. | 0.1.0 | L1 |
| [`quality-assurance`](skills/quality-assurance/SKILL.md) | Quality Engineering | Defines and operates quality gates and release quality criteria, and judges readiness from evidence. | 0.1.0 | L1 |
| [`test-strategy`](skills/test-strategy/SKILL.md) | Quality Engineering | Decides what to test, at which level, and how much, based on risk; covers test automation design. | 0.1.0 | L1 |
| [`performance-engineering`](skills/performance-engineering/SKILL.md) | Performance Engineering | Sets performance budgets, measures before changing, finds bottlenecks, and verifies improvements with data. | 0.1.0 | L1 |
| [`ci-cd-engineering`](skills/ci-cd-engineering/SKILL.md) | Platform Engineering and DevOps | Designs and maintains CI/CD pipelines: stages, gates, caching, secrets handling, and least-privilege permissions. | 0.1.0 | L1 |
| [`production-readiness`](skills/production-readiness/SKILL.md) | Platform Engineering and DevOps | Assesses whether a service or release is ready for production: operability, observability, rollback, security, and support, with evidence. | 0.2.0 | L1 |
| [`deployment-engineering`](skills/deployment-engineering/SKILL.md) | Platform Engineering and DevOps | Deploys safely: pre-deploy gates, mixed-version migration compatibility, staged rollout, smoke tests, and rollback triggers. | 0.3.0 | L1 |
| [`observability-engineering`](skills/observability-engineering/SKILL.md) | Reliability and Operations | Instruments failure paths with structured logs, metrics and symptom-based alerts, keeping secrets and personal data out. | 0.3.0 | L1 |
| [`incident-management`](skills/incident-management/SKILL.md) | Reliability and Operations | Runs live incident response: severity, mitigation before root cause, authorized actions only, timeline, and status updates. | 0.3.0 | L1 |
| [`root-cause-analysis`](skills/root-cause-analysis/SKILL.md) | Reliability and Operations | Blameless postmortems: evidence-based timeline, contributing factors across prevention, rollout, detection and response, owned corrective actions. | 0.1.0 | L1 |
| [`application-decommissioning`](skills/application-decommissioning/SKILL.md) | Reliability and Operations | Retires systems safely: consumers from evidence, data retention, staged reversible teardown, access revocation. | 0.1.0 | L1 |
| [`technical-debt-management`](skills/technical-debt-management/SKILL.md) | Engineering Management | Ranks technical debt by evidence of cost against effort and plans it to the available capacity, without changing code. | 0.1.0 | L1 |
| [`technical-documentation`](skills/technical-documentation/SKILL.md) | Documentation | Writes and audits technical documentation (READMEs, guides, how-tos, developer docs) that is accurate, task-oriented, and verified against the code. | 0.1.0 | L1 |
| [`project-lifecycle-management`](skills/project-lifecycle-management/SKILL.md) | Engineering Management | Tracks a project's lifecycle state: milestones, task states, evidence, gates, blockers, and continuation across sessions. | 0.1.0 | L1 |
| [`ai-code-verification`](skills/ai-code-verification/SKILL.md) | AI-Native Engineering | Verifies AI-produced changes before they are accepted: claims vs evidence, hallucinated APIs, scope creep, disabled checks, and fabricated results. | 0.1.0 | L1 |
| [`context-engineering`](skills/context-engineering/SKILL.md) | AI-Native Engineering | Curates what goes into an agent's context: project instructions, retrieved files, summaries, and context-window budgets. | 0.1.0 | L1 |

The full catalogue holds 190 taxonomy entries: 141 canonical skills (36 implemented), plus merged entries and one workflow. It is generated from the registry: [docs/specifications/SKILL-CATALOG.md](docs/specifications/SKILL-CATALOG.md).

## Compatibility

USES targets any client that supports the Agent Skills format. Compatibility is recorded only from executed in-client runs (`registry/compatibility.json`), never inferred from similar file formats.

| Client | Status | Evidence (2026-11-30, all 30 core skills installed) |
|---|---|---|
| Claude Code 2.1.314 | **Verified** | Loaded the right skill for 59 of 60 requests and a skill for none of 60 requests that belonged elsewhere |
| GitHub Copilot CLI 1.0.117 (Auto model) | **Partially supported** | Loaded the right skill for 30 of 30, but also activated on 11 of 30 requests that belonged elsewhere |
| OpenAI Codex, Cursor, Gemini CLI, OpenCode | Untested | Not available in the development environment |

Details: [docs/verification/v0.3.0-evaluation-report.md](docs/verification/v0.3.0-evaluation-report.md).

## How quality is measured

- **Structural checks** run on every change: `python3 tools/validator/validate.py`. They cover specification conformance, registry consistency, links, and secret patterns.
- **Activation evaluations** check that a skill's description routes the right requests to it, and keeps neighbouring requests away.
- **Functional and baseline evaluations** run the same task with and without the skill, and blind graders score both against binary rubrics.
- Results, including failures, are stored in [`evals/results/`](evals/results/). A test definition is never counted as a passing test.

The full method is in [docs/specifications/EVALUATION-STANDARD.md](docs/specifications/EVALUATION-STANDARD.md).

## Architecture

| Layer | Location |
|---|---|
| Governance: principles, gates, policies | `governance/`, `docs/specifications/` |
| Workflows (experimental): optional skill sequences | `workflows/` |
| **Skills: the product** | `skills/<id>/` |
| Adapters (planned) | `adapters/` |
| Tools: installer, doctor, validator, generators, status, evaluation runner | `tools/` (Python 3 standard library only) |

See [docs/architecture/repository-structure.md](docs/architecture/repository-structure.md) and the decision records in [docs/decisions/](docs/decisions/README.md).

## Specifications

- [Project Specification](docs/specifications/PROJECT-SPECIFICATION.md)
- [Skill Authoring Standard](docs/specifications/SKILL-AUTHORING-STANDARD.md)
- [Skill Catalog](docs/specifications/SKILL-CATALOG.md)
- [Evaluation Standard](docs/specifications/EVALUATION-STANDARD.md)
- [Implementation Roadmap](docs/specifications/IMPLEMENTATION-ROADMAP.md)

## Contributing

Contributions that make agents measurably better are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md): it covers the developer setup (Python ≥ 3.10, no packages), how to add a skill from `templates/`, evaluation evidence, and DCO sign-off. Governance is described in [GOVERNANCE.md](GOVERNANCE.md), conduct in [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md), and security reporting in [SECURITY.md](SECURITY.md).

## Project status and roadmap

```
python3 tools/status/status.py
```

This prints what has been completed, what is in progress, which evaluations actually ran, and what blocks the next release. The milestones are listed in [ROADMAP.md](ROADMAP.md).

## Limitations

- Every skill is **experimental (L1)**. Several meet the L2 evidence list in `EVALUATION-STANDARD.md` §9, but promotion is a maintainer decision and none has been promoted.
- Every functional, edge, and safety scenario has run, but each only once (n = 1), on one model family, graded by a separate instance of the same family. The results are indicative only.
- Activation was tested inside Claude Code and GitHub Copilot CLI only. Other clients are untested.
- In blind-graded comparisons, each of the 25 newer skills scored at least as well as an agent without it (better in 19). But with all 30 skills installed, Claude Code rarely loaded a skill during a concrete task, so install a focused pack rather than everything.
- 32 specialist skills that the implemented skills defer to, such as `database-migration` and `threat-modeling`, are not implemented yet. The implemented skills work standalone, but they hand off to skills that do not exist.
- Agent behaviour varies between models, versions, and runs. A skill update states the intended change in behaviour; it cannot guarantee identical behaviour.
- The repository is public, but private vulnerability reporting is not enabled yet (see [SECURITY.md](SECURITY.md)), and the copyright holder in [NOTICE](NOTICE) is unconfirmed.

## License

[Apache-2.0](LICENSE).
