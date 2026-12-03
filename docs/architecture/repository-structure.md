# Repository Structure

This page shows what exists now. The full proposed target is in `MASTER_PROMPT.md` §20. Directories are created only when they hold real content (`PROJECT-SPECIFICATION.md` §5).

```
.
├── AGENTS.md                  Agent operating rules for this repository
├── MASTER_PROMPT.md           Initial specification and implementation directive
├── README.md  LICENSE  NOTICE  CHANGELOG.md  ROADMAP.md
├── CONTRIBUTING.md  CODE_OF_CONDUCT.md  GOVERNANCE.md  SECURITY.md  SUPPORT.md
├── skills/<skill-id>/         Layer 03: canonical Agent Skills (flat)
├── workflows/                 Layer 02: optional, experimental skill sequences (documents, not skills)
├── governance/                Layer 01: quality gates
├── registry/                  Canonical machine-readable data
│   ├── catalog.json           Every taxonomy entry (canonical / merged / workflow)
│   ├── packs.json             Pack definitions (skill ID lists)
│   ├── compatibility.json     Client compatibility status and evidence
│   └── schemas/               JSON Schemas for registry, state, and evaluation files
├── evals/
│   ├── activation/<id>.json   Activation definitions (not results)
│   ├── correctness/<id>.json  Functional, edge, and safety scenario definitions (not results)
│   ├── fixtures/<name>/       Small sample projects used by scenarios
│   ├── oracles/<fixture>/     Hidden tests and reference solutions for deterministic grading
│   ├── interoperability/      Composition, collision and disambiguation probes
│   └── results/<id>.json      Executed evaluation records (the only evidence)
├── project/state.json         Project lifecycle state (tasks, gates, blockers)
├── templates/                 Skill, evaluation, ADR, and RFC templates
├── tools/                     Layer 05: Python standard-library tooling
│   ├── lib/usestools/         Shared parser, schema evaluator, and renderers
│   ├── installer/install.py   Install, update, pin, uninstall and roll back skills from local sources
│   ├── doctor/doctor.py       Client discovery, versions, installed skills, and discovery smoke tests
│   ├── validator/validate.py
│   ├── catalog-generator/generate.py
│   ├── validator/check_dco.py DCO sign-off check for pull request commits
│   ├── status/status.py
│   ├── evaluation-runner/     Routing and functional runners (no model calls); headless.py in-client harness (explicit model calls); oracle.py
│   ├── integration/           Collection checks: standalone install, references, boundaries, overlap, context size, packs
│   └── tests/
├── docs/
│   ├── specifications/        The five foundation specifications
│   ├── getting-started/       Installation and choosing skills (profiles)
│   ├── verification/          Milestone verification reports and evaluation designs
│   ├── decisions/             ADRs
│   └── architecture/          This page
├── .github/                   CI workflow, issue and PR templates, Dependabot
└── .claude/skills/            agent-skill-architect: the maintainer's orchestrator skill used to build USES; tracked, not part of the USES distribution
```

Not yet created, deliberately (YAGNI): `packs/` (packs live in `registry/packs.json`), `profiles/` (a documented pack mapping in `docs/getting-started/choosing-skills.md`), `agents/`, `adapters/`, `integrations/`, `examples/`, and `registry/dependencies.json` (ADR-0003). `docs/verification/v0.5.0-lifecycle-design.md` §3 records why each one was deferred or rejected for v0.5.0. `tools/evaluation-runner/` covers activation routing and functional, safety, and baseline runs (T-027, done in v0.2.0).

## Starting state

Recorded in the first implementation session (2026-11-29). The directory held only `AGENTS.md`, `MASTER_PROMPT.md`, and `.claude/skills/agent-skill-architect/`. It was not a git repository and had no USES components. Every other file was created in that session.

## Distribution boundary

Only `skills/<skill-id>/` directories are distributed as skills. Everything else is repository infrastructure. A skill never references a file outside its own directory; the validator enforces this.
