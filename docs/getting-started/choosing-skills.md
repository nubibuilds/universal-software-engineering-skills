# Choosing skills: application profiles

Every installed skill adds its description to the agent's context in every session. The 30 core descriptions take about 3,958 tokens together, measured by `python3 tools/integration/integration.py`, so install what the project needs rather than everything.

A profile is a starting point for one kind of application: the packs to install, plus the individual skills worth adding. Packs are defined in `registry/packs.json`, and `python3 tools/installer/install.py list --pack <id>` shows their members. All packs are experimental while their skills are L1, so installing them needs `--allow-experimental` ([installation](installation.md)).

## Start with `essential`

`essential` covers everyday coding-agent work on any codebase: understanding the code, implementing, debugging, reviewing, testing, secure coding, verifying agent output, and keeping documentation accurate. Then add what the application type calls for.

## Profiles

| Application type | Add packs | Add skills | Why |
|---|---|---|---|
| Web application (frontend and backend in one repository) | `frontend`, `backend` | `production-readiness` | UI, API and data changes in one place; launch reviews |
| Backend service or API | `backend`, `delivery`, and `operations` once it runs in production | `system-design` | Contracts, storage, pipelines and go-live checks matter more than UI |
| Frontend or design-system work | `frontend` | — | Components, accessibility and tokens; no server concerns |
| Mobile or desktop application | `frontend` | `performance-engineering` | The UX, UI and accessibility skills are platform-neutral. USES has no mobile- or desktop-specific skill yet |
| Library or SDK | `quality` | `api-engineering`, `technical-documentation` | Public API stability, tests and documentation, with no deployment |
| CLI tool | `quality` | `technical-documentation` | Behaviour, tests and usage documentation |
| Distributed system | `architecture`, `backend`, `delivery` | — | Runtime topology, failure handling and operational readiness |
| Legacy or brownfield modernisation | `architecture`, `quality` | `code-refactoring`, `technical-debt-management` | Understanding before changing, debt ranked by evidence, and behaviour-preserving refactoring. `legacy-modernization` is planned, not implemented |
| Security-sensitive application | `security` | — | Add it to whichever profile fits the application |
| Long or multi-session agent work | `agentic`, `planning` | — | Context control, verification of agent output, and state that survives sessions |

Some of these combinations were evaluated end to end against an agent without skills (n = 1 each; `docs/verification/v0.5.0-lifecycle-beta-report.md` §4): `essential`, `essential` + `quality`, `essential` + `security`, `architecture` + `quality` + `code-refactoring`, and `operations`. None scored below the baseline, and with these 4–10 skills installed, the right skill loaded in every run. The other rows are recommendations only. Results for individual skills are in `docs/specifications/SKILL-CATALOG.md`.

## Install a profile

Packs and skills can be combined in one command. For example, the backend service profile for Claude Code:

```sh
python3 tools/installer/install.py install --pack essential --client claude --project ~/code/svc --allow-experimental
python3 tools/installer/install.py install --pack backend --pack delivery system-design --client claude --project ~/code/svc --allow-experimental
```
