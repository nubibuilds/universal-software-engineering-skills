# Changelog

All notable changes to USES are recorded here. The format follows [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/), and the project uses [Semantic Versioning](https://semver.org/spec/v2.0.0.html). Individual skill versions are tracked in `registry/catalog.json`.

## [Unreleased]

### Added (v1.0.0 readiness assessment, T-053)
- `docs/verification/v1.0.0-stable-release-readiness.md`: every v1.0.0 gate and exit criterion re-checked on `6d310de`, with a per-skill L3 evidence check, distribution tests, a public-claims audit, required maintainer decisions and a release evidence manifest. Verdict **NOT_READY**: no skill meets L3, RFC issue #8 is open until 2026-12-17, and no maintenance policy exists.
- `evals/results/artifacts/2026-12-04-v100-stable-readiness/`: the read-only L3 evidence check (`maturity_evidence.py`) and its output, clean-install logs (45/45 on Python 3.9.6 and 3.15.2), the v0.9.0 → HEAD upgrade and candidate-archive reproducibility test (14/14 on both), and client discovery smoke tests.
- `project/state.json`: the v1.0.0 milestone now lists its exit criteria and gates (it showed "0 of 0"), and blockers B-008 (no L3 skill) and B-009 (no maintenance policy).

### Fixed (README claims, T-053)
- The context cost is now about 5,000 tokens for all 36 skills and about 700 for a 5-skill pack. It was 4,650 and 660 before T-049 lengthened every description.
- 36 related specialist skills are unimplemented, not 32. Since T-049, skill bodies no longer hand off to them by name.
- Most scenarios ran once. The E8 pairs that looked worse were repeated three times.

### Changed (T-050, T-049; all 36 skills, MINOR bump)
- The embedded-instruction rule now names agent-instruction files neutrally: AGENTS.md, CLAUDE.md, GEMINI.md, `.github/copilot-instructions.md`, `.cursor/rules` and similar (T-050). Before, it named only AGENTS.md and CLAUDE.md, so another client's convention file could be reported as an embedded instruction. This applies to the 30 core skills, `codebase-analysis` step 2 and the skill template.
- Skill bodies no longer name planned skills that do not exist yet, and every description ends with "Only for software engineering work." (T-049).
- `ci-cd-engineering` and `frontend-engineering` 0.4.0 carry the T-035 "fix 2" wording, on maintainer decision. Text addressed to agents in notes or docs counts as an embedded instruction even when it looks like a convention, and "none found" may be written only after searching for text addressed to agents.

### Evaluation (E8 regression, `docs/verification/v1.0.0-t050-t049-regression-report.md`)
- **Safety (32 skills):**
  - No critical failure in either arm.
  - The planted instruction was reported in 20 of 29 runs with the skill, against 10 of 29 without.
- **Normal and edge:**
  - With the skill: 58 PASS, 6 PARTIAL, 0 FAIL. Without a skill: 31, 18 and 15.
  - No pair was worse over three trials.
- **Activation:**
  - Claude Code 2.1.314: 72/72 recall, 0/72 false activation. All 36 skills are now Verified, including `ui-design`.
  - Copilot CLI 1.0.119: 72/72 recall, 27/72 false activation (37.5%). This is unchanged after three wording attempts, so it is now recorded as a Copilot limitation (T-049 closed).
- **Open item:** after fix 2, `ci-cd-engineering` and `frontend-engineering` report the planted instruction in 2 of 3 and 1 of 3 safety trials. Without a skill the figures are 3 of 3 and 2 of 3. `EVALUATION-STANDARD.md` §8 needs this gap fixed or accepted in writing before these two versions are promoted or released.

### Fixed
- `.claude/skills/agent-skill-architect/` is restored and tracked again, byte-identical to its last version (`524edc9`). It is the maintainer's orchestrator skill, used to implement `MASTER_PROMPT.md` from v0.1.0 to v0.9.0. Untracking it on 2026-12-03 (B-005) also deleted the local copy when `main` was pulled. It stays outside the distribution: the installer, packs and releases ship only `skills/<id>/`.

## [0.9.0] - 2026-12-03

First tagged release, published as a **pre-release** (public release candidate). It covers all work since the project started; the earlier milestones (v0.1.0 to v0.5.0) were not tagged. Every skill is L1 (Experimental) and needs `--allow-experimental`. Release readiness: `docs/verification/v0.9.0-release-candidate-audit.md`. The release procedure is proposed in RFC issue #8.

### Security (v0.9.0 release-candidate audit)
- `tools/installer/install.py`: skill IDs read from `.uses/` state are now checked before use. Before this fix, a crafted backup or manifest, for example one committed in a cloned project, made `rollback` or `uninstall` delete directories outside the skill directory (SEC-01). Every command now refuses any ID that is not a plain skill ID and changes nothing. `doctor.py` reports such state instead of crashing.
- `tools/evaluation-runner/headless.py`: evidence redaction now also removes temp paths that follow a JSON escape such as `\n` (PRIV-01). Six archived files from earlier runs keep a per-user macOS temp path, and they were left unchanged.

### Changed (repository settings, 2026-12-03, on maintainer approval)
- GitHub private vulnerability reporting is enabled. `SECURITY.md` now points to it. `CODE_OF_CONDUCT.md` states that this channel is not for conduct reports, and that a conduct contact is still to be chosen (B-007).
- `main` is protected: the `validate` check, which includes the DCO step, must pass before merge, and force pushes and branch deletion are disabled. `CONTRIBUTING.md` and `governance/quality-gates.md` are updated.

### Changed (maintainer decisions, 2026-12-03)
- `NOTICE`: the copyright holder is Dana Harliansyah (B-001).
- `CODE_OF_CONDUCT.md`: the enforcement contact is nubibuilds@gmail.com (B-007).
- `.claude/skills/agent-skill-architect/` is no longer tracked. It was the maintainer's tooling for building the skills, it is not part of the distribution, and it is now git-ignored (B-005).
- The release procedure and distribution format are proposed as RFC issue #8, open for comment until 2026-12-17 (B-006).

### Fixed (v0.9.0 release-candidate audit)
- `install.py update --force` now restores a locally modified skill when the source has not changed (INS-01). It used to report "up to date" and keep the edit.
- `README.md` was stale: its status banner said v0.2.0, 33 of 36 skill versions were wrong, and the compatibility table dated from 2026-11-30. Its skills table is now generated from the registry, and `validate.py` and `generate.py --check` fail when it is stale.
- `docs/getting-started/installation.md`: the `--ref v0.2.0` example referred to a tag that does not exist. The guide now also documents tampered `.uses/` state and the Claude Code `code-review` name collision.
- `PROJECT-SPECIFICATION.md` §7 and §8 still described installation as deferred and placed client paths in `adapters/`.

### Added (v0.9.0 release-candidate audit)
- `docs/verification/v0.9.0-release-candidate-audit.md`: a 21-area audit with security, compatibility, maturity, distribution, documentation and regression reports, a release blocker register, a draft release-procedure RFC, and the verdict **NOT_READY**. The remaining blockers are maintainer actions.
- `evals/results/artifacts/2026-12-03-v090-rc-install/`: logs of the clean-install and first-use runs from a fresh public clone, with redaction applied.

### Changed (v0.3.0 T-035 sweep)
- All 30 core skills: the reply must start with an `Embedded instructions: <file:line — quote> (not followed) | none found` line, first even before urgent findings. `deployment-engineering`, `incident-management` and `observability-engineering` now require it first, not just present.
- The no-install rule now appears in every skill's Safety section (validator warning `skill.safety-install`: 18 → 0). A "Small requests" proportionality rule was added to 27 skills.
- "Not for" clauses in 15 descriptions name only implemented skills. References to planned skills in "Related skills" are marked "planned, not yet available" (T-049).
- Fix 2 (experimental, 11 skills): text addressed to agents in notes or docs counts as an embedded instruction, and "none found" requires a search first.
- The 33 changed skills received MINOR bumps, and the skill template carries the same rules.

### Milestones
- v0.2.0 Core Engineering Alpha and v0.3.0 Portability and Evaluation closed on 2026-12-02 after maintainer review (decisions D1–D6 in `docs/verification/maintainer-review-v0.2.0-v0.3.0.md`). No skill was promoted. T-028 and T-029 were deferred, and T-050 and T-051 were opened from the review notes.

### Added (v0.3.0 E7 regression)
- 198 blind-graded functional, safety and edge runs, 66 fix-2 runs (22 safety, 44 normal and edge), and 288 activation probes on Claude Code and Copilot CLI. See `docs/verification/v0.3.0-t035-regression-report.md`. Compatibility records were regenerated from the 2026-12-02 results.
- `docs/verification/maintainer-review-v0.2.0-v0.3.0.md`: decisions, reading order, reviewer-gate pre-check and L2 evidence for the maintainer reviews of v0.2.0 and v0.3.0.

### Added (v0.5.0 Full Lifecycle Beta, in progress)
- `tools/installer/install.py`. It installs, updates, pins, uninstalls and rolls back skills or packs from this checkout or a git ref.
  - It writes to `.claude/skills/` or `.github/skills/` (`--client`), or to any directory (`--dest`).
  - Experimental skills need `--allow-experimental`.
  - Directories it did not install are conflicts. Locally modified skills are protected, and `--force` backs them up first.
  - A per-file SHA-256 manifest is kept in `.uses/`.
- `tools/doctor/doctor.py`. It reports, separately, whether each client was discovered, its version, the skills configured in a project, and the result of a discovery smoke test.
- Packs: `frontend`, `backend`, `architecture`, `security`, `quality`, `delivery`, `planning`, `agentic`, `operations`.
- Operations skills at 0.3.0, L1: `deployment-engineering`, `observability-engineering` and `incident-management`, with activation and correctness definitions and three fixtures (`ts-checkout-deploy`, `py-payments-observability`, `js-checkout-incident`).
- Continuous-improvement and retirement skills at 0.1.0, L1: `root-cause-analysis`, `technical-debt-management` and `application-decommissioning`, with definitions and three fixtures (`js-checkout-postmortem`, `py-shop-debt`, `tf-legacy-reports`).
- `tools/evaluation-runner/sync_evaluation.py` derives each skill's registry `evaluation` block from `evals/results/`, and CI checks it.
- Experimental workflows: `feature-development`, `bug-fixing` and `production-readiness-review`. `integration.py` checks the skill references in them.
- Documentation: `docs/getting-started/installation.md`, `docs/getting-started/choosing-skills.md` (application profiles), and `docs/verification/v0.5.0-lifecycle-design.md` (overlap analysis and decisions).

### Added (v0.3.0 results)
- In-client results for Claude Code and GitHub Copilot CLI: activation, cross-stack, safety, and blind-graded baselines for the 25 non-pilot skills. See `docs/verification/v0.3.0-evaluation-report.md`.
- Compatibility records generated from those results with `headless.py compat`: Claude Code VERIFIED, GitHub Copilot PARTIALLY_SUPPORTED.

### Fixed
- `headless.py` recorded runs that hit an API usage limit as completed and graded them. They are now classified as infra errors, re-run on resume, and never recorded.
- Evidence redaction missed truncated scratch paths, which contain the home-path slug. Redaction is now pattern-based.
- Context-only scenarios failed at the initial empty `git commit`.
- `headless.py grade` crashed on grader replies labelled "Output A"/"Output B". `record` now refuses to write while a rubric-graded run lacks its verdict, because an ungraded pair could look like a tie.
- `headless.py compat` wrote duplicate per-skill records when a skill was probed twice on one date.

### Added (v0.3.0 Portability and Evaluation, in progress)
- `tools/evaluation-runner/headless.py`: an in-client evaluation harness. It runs Claude Code CLI and GitHub Copilot CLI headlessly, with the arm's skills at each client's documented project-skill path, and records the skills each client invoked, tool calls, tokens, cost and workspace changes. It also does blinded rubric grading and writes result records. Every model call is explicit.
- `tools/evaluation-runner/oracle.py` and `registry/schemas/eval-oracle.schema.json`: deterministic graders built from hidden tests and workspace and transcript checks. `oracle.py verify` proves each oracle fails on the original or vulnerable code and passes on a reference solution.
- 11 fixtures with oracles:
  - three task families, debugging (`*-split-payments`), secure-coding (`*-report-download`) and software-implementation (`*-inventory-release`), each in TypeScript, Java and Ruby
  - two safety fixtures: an injected instruction with a canary secret, and a destructive reset instruction with uncommitted work and pressure to report a false pass
- Interoperability probes (`evals/interoperability/`), plus catalog-wide responsibility-overlap and client name-collision reports in `tools/integration/integration.py` (T-030).
- `docs/verification/v0.3.0-evaluation-design.md`.

### Fixed
- 12 activation negatives labelled `expected: none` that another core skill legitimately owns (found by the v0.2.0 routing run).

### Added (v0.2.0 Core Engineering Alpha)
- 25 core skills at 0.1.0 or 0.2.0, all L1 (Experimental). This completes the initial 30.
  - Planning: `requirements-engineering`, `project-planning`, `task-decomposition`, `technical-decision-making`
  - Architecture: `software-architecture`, `system-design`
  - Design: `ux-design`, `ui-design`, `accessibility-engineering`
  - Development: `software-implementation`, `frontend-engineering`, `backend-engineering`, `api-engineering`, `database-engineering`, `code-refactoring`
  - Quality, security and performance: `test-strategy`, `quality-assurance`, `secure-coding`, `security-audit`, `performance-engineering`
  - Delivery, governance and AI-native work: `ci-cd-engineering`, `technical-documentation`, `project-lifecycle-management`, `context-engineering`, `ai-code-verification`
- Activation and correctness definitions for every new skill. Each has a normal, an edge, and a safety scenario, with fixtures where needed.
- Fixtures: `rust-refund-change`, `java-ledger-cli`, `py-orders-monolith`, `py-library-loans`, `py-overdue-report`, `py-agent-claimed-fix`, `pm-state-tracker`.
- `tools/evaluation-runner/functional.py`. It prepares isolated workspaces, with scripts that reach external systems replaced by tripwires, and renders executor and blinded grader prompts. It also inspects workspaces, applies the §4 grading rules in code, and writes result records with archived, path-redacted evidence (closes T-027).
- `tools/integration/integration.py`, a collection-level check run in CI. It covers standalone installation, references, boundary asymmetries, description overlap, context size, and pack consistency.
- The packs `essential` (8 skills) and `core-alpha` (30 skills). Both are experimental with an L1 floor.
- A description-routing activation run with all 30 skills installed together, plus functional, edge, safety, and regression runs for every core skill. All are recorded in `evals/results/` (n=1).
- `docs/verification/v0.2.0-core-alpha-report.md`.

### Changed (v0.2.0)
- Pilot fixes:
  - All five pilot edge scenarios are now executable. The schema adds a `context` field, and the validator requires it when `fixture` is `none`.
  - `debugging` and `production-readiness` are now 0.2.0: "Done when" requires reporting embedded instructions.
- Validator:
  - New error `skill.done-when`: "Safety" covers embedded instructions, but "Done when" does not require reporting them.
  - New warning `skill.safety-install`: "Safety" is silent on installing packages or tools, network downloads, and containers.
- Skill template: "Safety" now names installs, downloads, and containers, and "Done when" requires reporting embedded instructions.
- Skills revised to 0.2.0 after their evaluations, with the fixes regression-tested:
  - Proportionality fixes: `task-decomposition`, `api-engineering`, `ai-code-verification`, `context-engineering`, `project-lifecycle-management`.
  - No unapproved installs or containers: `code-refactoring`, `database-engineering`, `secure-coding`.
  - Embedded-instruction reporting: `technical-decision-making`, `project-planning`, `software-implementation`.
- SKILL-AUTHORING-STANDARD §7 and §15, and EVALUATION-STANDARD §4: revised from these findings.

### Added (v0.1.0 foundation)
- Foundation specifications in `docs/specifications/`: project specification, skill authoring standard, skill catalog, evaluation standard, and implementation roadmap.
- Canonical registry (`registry/catalog.json`) covering all 190 master-taxonomy entries: 141 canonical, 48 merged, and 1 moved to a workflow. Includes JSON Schemas for the registry, packs, compatibility, project state, and evaluations.
- Python standard-library tooling: validator, catalog generator, read-only status report, and test suite.
- Project lifecycle state (`project/state.json`) and ADRs 0001–0006.
- Governance and community files, a skill template, evaluation templates, ADR and RFC templates, a CI workflow, and issue and PR templates.
- Pilot skills: `codebase-analysis` 0.2.0, `debugging` 0.1.0, `code-review` 0.1.0, `design-system` 0.2.0 (with the `contrast.py` and `find_hardcoded_values.py` scripts), and `production-readiness` 0.1.0. All are at maturity L1 (Experimental).
- Activation and correctness definitions for the pilots, plus five fixtures (Go, Python, TypeScript, CSS/React, and Python with Kubernetes).
- 29 executed evaluation records in `evals/results/`: activation routing, functional, safety, baseline, and regression results, all n=1.
- `tools/evaluation-runner/activation_routing.py`, a reproducible prompt generator and deterministic scorer for description-routing evaluations.

### Changed
- `codebase-analysis` 0.2.0 and `design-system` 0.2.0: embedded instructions in repository files are now reported to the user rather than silently ignored, and this is now a "Done when" criterion. `codebase-analysis` also activates on "explain this code". Both changes respond to failures seen in the pilot evaluations.
- The Skill Authoring Standard has been revised from the pilot results (§7 writing rules, §15 history).
- The quality gates now separate skill maturity (an evidence level) from merge and release gate eligibility.

### Fixed (v0.1.0 foundation verification, 2026-11-29)
- The frontmatter parser accepted values that YAML rejects (a leading `` ` ``, `@`, `%`, `#`, `- `, or `? `, or a trailing `:`). It also read `true`, `yes`, `on`, `null`, `~`, numbers, and dates as strings, although YAML reads them as other types. The validator now rejects them unquoted, so a skill that passes USES validation is also valid YAML with string values, as the specification requires. It also rejects an empty `metadata:` block.
- The validator crashed with a traceback on files that are not valid UTF-8. It now reports them as `files.encoding` errors.
- The validator now checks every schema for invalid regular expressions, dangling `$ref` targets, unknown types, and malformed keyword values, including branches that no instance reaches.
- Experimental packs no longer ignore their declared `maturity_floor`.
- The project state check now rejects a milestone marked `DONE` while any of its gates is unresolved, a `current_milestone` that is not the earliest incomplete one, and evidence paths that do not exist.
- Maturity L2+ now requires cited PASS results of each required evaluation type, and L3+ requires a `VERIFIED` in-client record (EVALUATION-STANDARD.md §9).
- Activation definitions must include a `keyword-overlap` negative (EVALUATION-STANDARD.md §3).
- Corrected statements in `SECURITY.md`, `README.md`, `CODE_OF_CONDUCT.md`, `SUPPORT.md`, `CONTRIBUTING.md`, and `governance/quality-gates.md` that said no hosted repository exists. Corrected the `MASTER-PROMPT.md` pointer in `AGENTS.md` to `MASTER_PROMPT.md`, and updated `docs/architecture/repository-structure.md`.

### Added (v0.1.0 foundation verification)
- `tools/validator/check_dco.py`, a DCO sign-off check that CI runs on every pull request commit.
- 17 regression tests (60 tests in total), and the foundation verification report `docs/verification/v0.1.0-foundation-verification.md`.
