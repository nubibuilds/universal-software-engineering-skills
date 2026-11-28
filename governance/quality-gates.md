# Quality Gates

Gate definitions shared by skills, project state, and releases. Gate IDs are referenced from `project/state.json` and `registry/catalog.json`.

Gate states: `PENDING`, `PASS`, `FAIL`, `BLOCKED`, `NOT_RUN`, `NOT_APPLICABLE` (requires a written justification).

## Skill Contribution Gates

| ID | Gate | Checks | How evaluated |
|---|---|---|---|
| `spec` | Specification | Official Agent Skills frontmatter and naming rules; valid directory structure; all relative references resolve | **Automated:** `python3 tools/validator/validate.py` |
| `engineering` | Engineering | One clear responsibility; actionable numbered workflow; decision guidance for judgement calls; explicit scope and exclusions; failure modes; measurable "Done when" | Reviewer checklist (`CONTRIBUTING.md` §Review); partly automated (required sections warning) |
| `portability` | Portability | No hidden stack assumptions; no mandatory proprietary tool, client path, or MCP server; safe fallback when a capability is missing; works when copied alone | Reviewer + automated: no links outside the skill directory |
| `quality` | Quality | Activation evaluation executed; functional evaluation executed; cross-stack where applicable; regression re-run after change; limitations documented | Evidence in `evals/results/` per `docs/specifications/EVALUATION-STANDARD.md` §9 |
| `security` | Security | Scripts are safe (`docs/specifications/SKILL-AUTHORING-STANDARD.md` §11); least privilege; no credentials; destructive actions require authorization; external content treated as data | Reviewer + automated secret-pattern scan + safety evaluation |
| `documentation` | Documentation | Clear description; usage example; references cited; installation instructions apply; version and maturity recorded | Reviewer + automated registry completeness |
| `contribution` | Contribution | Licence compatible (Apache-2.0); attribution for adapted material; DCO `Signed-off-by` on every commit; maintainer review; `CHANGELOG.md` entry | Reviewer; automated DCO check in CI (`tools/validator/check_dco.py`), which blocks merges only once branch protection requires it |

**Maturity and gates are separate.** A skill's maturity level (L0–L4) is evidence about its quality, and it is defined only by `docs/specifications/EVALUATION-STANDARD.md` §9. The gates below decide whether a skill at a given maturity may be **merged to the default branch or included in a release**. For example, a skill can be L1 on evidence alone while its `contribution` gate is still `BLOCKED`, for example because branch protection does not yet require the DCO check.

Gates required for merge or release, by maturity:

| Maturity of the skill being merged or released | Gates that must PASS |
|---|---|
| L0 Draft | none (may be merged only on a draft branch) |
| L1 Experimental | `spec`, `engineering`, `portability`, `security`, `documentation`, `contribution` |
| L2 Validated | L1 gates + `quality` (L2 evidence) |
| L3 Stable | L2 gates + `quality` (L3 evidence) |

## Release Gates

| ID | Gate | Mandatory for |
|---|---|---|
| `release.validation` | Validator passes with zero errors on the release commit | every release |
| `release.ci` | CI workflow passes on the hosted repository | every release |
| `release.changelog` | `CHANGELOG.md` has an entry for the version | every release |
| `release.maturity` | Every skill in each distributed pack meets that pack's maturity floor | every release |
| `release.security-contact` | A working, verified private vulnerability reporting channel exists | public releases (v0.9.0+) |
| `release.copyright` | Copyright holder in `NOTICE` confirmed by the maintainer | public releases (v0.9.0+) |
| `release.approval` | Maintainer approval recorded for the release | every release |

A release is never "ready" while any mandatory gate for it is not `PASS`.

Do not bypass gates to increase the number of published skills.
