# Repository Structure

This page shows what exists now. The full proposed target is in `MASTER_PROMPT.md` §20. Directories are created only when they hold real content (`PROJECT-SPECIFICATION.md` §5).

```
.
├── AGENTS.md                  Agent operating rules for this repository
├── MASTER_PROMPT.md           Initial specification and implementation directive
├── README.md  LICENSE  NOTICE  CHANGELOG.md  ROADMAP.md
├── CONTRIBUTING.md  CODE_OF_CONDUCT.md  GOVERNANCE.md  SECURITY.md  SUPPORT.md
├── skills/<skill-id>/         Layer 03: canonical Agent Skills (flat)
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
│   └── results/<id>.json      Executed evaluation records (the only evidence)
├── project/state.json         Project lifecycle state (tasks, gates, blockers)
├── templates/                 Skill, evaluation, ADR, and RFC templates
├── tools/                     Layer 05: Python standard-library tooling
│   ├── lib/usestools/         Shared parser, schema evaluator, and renderers
│   ├── validator/validate.py
│   ├── catalog-generator/generate.py
│   ├── validator/check_dco.py DCO sign-off check for pull request commits
│   ├── status/status.py
│   ├── evaluation-runner/     Activation-routing and functional runners: prompts, tripwired workspaces, grading rules, result records (no model calls)
│   ├── integration/           Collection checks: standalone install, references, boundaries, overlap, context size, packs
│   └── tests/
├── docs/
│   ├── specifications/        The five foundation specifications
│   ├── decisions/             ADRs
│   └── architecture/          This page
├── .github/                   CI workflow, issue and PR templates, Dependabot
└── .claude/skills/            Local tooling used by the maintainer's agent; not part of the USES distribution
```

Not yet created, deliberately (YAGNI): `packs/` (packs live in `registry/packs.json`), `workflows/`, `agents/`, `profiles/`, `adapters/`, `integrations/`, `examples/`, `registry/dependencies.json` (ADR-0003), `tools/installer`, and `tools/doctor`. The roadmap schedules each of these. `tools/evaluation-runner/` covers activation routing and functional, safety, and baseline runs (T-027, done in v0.2.0).

## Starting state

Recorded in the first implementation session (2026-11-29). The directory held only `AGENTS.md`, `MASTER_PROMPT.md`, and `.claude/skills/agent-skill-architect/`. It was not a git repository and had no USES components. Every other file was created in that session.

## Distribution boundary

Only `skills/<skill-id>/` directories are distributed as skills. Everything else is repository infrastructure. A skill never references a file outside its own directory; the validator enforces this.
