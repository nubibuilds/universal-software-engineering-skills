# Changelog

All notable changes to USES are recorded here. The format follows [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/), and the project uses [Semantic Versioning](https://semver.org/spec/v2.0.0.html). Individual skill versions are tracked in `registry/catalog.json`.

## [Unreleased]

### Added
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
