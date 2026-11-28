# Universal Software Engineering Skills (USES)

**Engineering knowledge for any stack, any agent, any application.**

USES is an open-source collection of [Agent Skills](https://agentskills.io/specification). Skills are folders of instructions that AI coding agents load on demand. These ones help agents *practise software engineering*: understanding a codebase before changing it, finding root causes instead of patching symptoms, reviewing changes with evidence, and judging whether something is ready to ship.

> **Status: pre-release (v0.1.0 foundation in progress).** Five pilot skills exist at maturity **L1 (Experimental)**. No skill is stable yet. Compatibility with every client is **UNTESTED**. See [Limitations](#limitations).

## The problem

AI coding agents write plausible code quickly. They also skip the parts of engineering that prevent defects: they guess the stack, run the wrong test command, fix the first plausible cause, approve changes without reading the callers, and declare "done" without evidence. USES encodes those missing procedures as small, technology-agnostic skills. Each skill is evaluated against a baseline agent that does not have it.

## Quick start: use one skill

Each skill is a standalone directory. Copy it into the location where your agent client discovers skills. That location differs by client, so check your client's documentation.

```
cp -R skills/debugging <your-client-skills-directory>/
```

Nothing else is required: no package, no server, no account. Your agent loads the skill when a request matches its description.

## Available skills

| Skill | What it does | Maturity |
|---|---|---|
| [`codebase-analysis`](skills/codebase-analysis/SKILL.md) | Builds an evidence-based map of an unfamiliar codebase: stack, commands, entry points, conventions, risks | L1 |
| [`debugging`](skills/debugging/SKILL.md) | Reproduce → hypothesise → experiment → root cause → fix → prove with a regression test | L1 |
| [`code-review`](skills/code-review/SKILL.md) | Severity-ranked, evidence-backed review of a diff, with a verdict | L1 |
| [`design-system`](skills/design-system/SKILL.md) | Audits and extends design tokens and components. Includes contrast and hardcoded-value scripts. | L1 |
| [`production-readiness`](skills/production-readiness/SKILL.md) | Tiered, evidence-backed readiness review, with a go/no-go *recommendation* for a human to decide | L1 |

The full catalogue holds 190 taxonomy entries: 141 canonical skills to be built, plus merged entries. It is generated from the registry: [docs/specifications/SKILL-CATALOG.md](docs/specifications/SKILL-CATALOG.md). Packs (curated sets of skills) will be defined once enough skills meet a pack's maturity floor.

## Compatibility

USES targets any client that supports the Agent Skills format, including Claude Code, OpenAI Codex, Cursor, GitHub Copilot, Gemini CLI, and OpenCode. **None of them has been verified yet.** USES records compatibility only from executed evidence (`registry/compatibility.json`), and never infers it from similar file formats.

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
| Workflows (planned) | `workflows/` |
| **Skills: the product** | `skills/<id>/` |
| Adapters (planned) | `adapters/` |
| Tools: validator, generators, status, evaluation runner | `tools/` (Python 3 standard library only) |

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

- Every skill is **experimental (L1)**, and none has passed the L2 thresholds.
- Evaluations so far are single trials (n = 1), run on one model family, so they are indicative only.
- Activation was tested with a description-routing proxy, not inside real clients.
- Agent behaviour varies between models, versions, and runs. A skill update states the intended change in behaviour; it cannot guarantee identical behaviour.
- The repository is public, but private vulnerability reporting is not enabled yet (see [SECURITY.md](SECURITY.md)), and the copyright holder in [NOTICE](NOTICE) is unconfirmed.

## License

[Apache-2.0](LICENSE).
