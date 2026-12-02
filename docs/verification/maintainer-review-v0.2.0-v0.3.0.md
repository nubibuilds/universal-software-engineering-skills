# Maintainer Review Packet: v0.2.0 and v0.3.0

- Prepared: 2026-12-02, on branch `feat/v0.3.0-t035-sweep`.
- Purpose: everything the maintainer needs to close the two open review gates. The agent prepared it; **no gate in it is marked PASS on the maintainer's behalf.**
- Live state: `project/state.json`. Gate definitions: `governance/quality-gates.md`. Review checklist: `CONTRIBUTING.md` §Review.

## 1. Decisions you need to make

| # | Decision | Gate it closes | Where to look |
|---|---|---|---|
| D1 | Accept or reject the v0.2.0 exit report | v0.2.0 `maintainer-review` | [v0.2.0-core-alpha-report.md](v0.2.0-core-alpha-report.md), §Verdict and §Known limitations |
| D2 | Reviewer gates (`engineering`, `portability`, `security`, `documentation`) for the implemented skills | v0.2.0 `skill-gates-reviewer` | §3 below, then the skill files themselves |
| D3 | Accept or reject the v0.3.0 evaluation report and the T-035 regression report | v0.3.0 maintainer review | [v0.3.0-evaluation-report.md](v0.3.0-evaluation-report.md), [v0.3.0-t035-regression-report.md](v0.3.0-t035-regression-report.md) |
| D4 | Which skills, if any, to promote to L2 | v0.3.0 `quality` gate at L2 (roadmap §3) | §4 below |
| D5 | What to do about fix 2 and the embedded-instruction limitation | T-035 closure; §8 written acceptance for two "worse than baseline" pairs | regression report §6 |
| D6 | Accept the remaining open items as v0.3.0 limitations, or keep the milestone open | v0.3.0 exit | §5 below |

You can answer them in any order. A short reply is enough, for example: "D1 PASS. D2 PASS for all except X (reason). D4: promote A, B. D5 option 1. D6 accept." The agent then records each decision in `project/state.json` with your wording as the evidence. PR #2 and PR #3 carry no GitHub review record, so this written record is what the gates will cite.

### Decisions recorded

| # | Date | Maintainer's answer | Recorded as |
|---|---|---|---|
| D1 | 2026-12-02 | "D1 PASS" | v0.2.0 `maintainer-review` PASS |
| D2 | 2026-12-02 | "pass dengan dua catatan" (PASS with two notes) | v0.2.0 `skill-gates-reviewer` PASS; notes → T-050 (portability: other clients' agent-instruction files) and T-051 (documentation: cite sources by URL). **v0.2.0 DONE** |
| D3 | 2026-12-02 | "terima" (accepted) | v0.3.0 evaluation report and T-035 regression report accepted |
| D4 | 2026-12-02 | "tidak ada promosi" (no promotion) | v0.3.0 `quality-l2` NOT_APPLICABLE; all skills stay L1 |
| D5 | 2026-12-02 | "opsi 1" (option 1) | Keep fix 2 in the 11 skills and accept the embedded-instruction limitation as measured. Normal and edge re-runs done 2026-12-02: 22 pairs, skill worse in 0 (T-035 report §3a); T-035 DONE |
| D6 | 2026-12-02 | "terima sebagai limitasi dan tutup v0.3.0" (accept as limitations and close v0.3.0) | v0.3.0 `maintainer-review` PASS; T-028 and T-029 DEFERRED to the v0.9.0 track with justification; **v0.3.0 DONE** |

## 2. Reading order (about 45 minutes)

1. v0.2.0 report: §Verdict, §Skill maturity, §Known limitations.
2. v0.3.0 report: §1 Summary, §2 Integrity incidents, §9 Exit criteria.
3. T-035 regression report: §1 Verdict, §4 Embedded instructions, §6 Decision.
4. Two or three skills in full, chosen from §3 (suggested: `debugging`, `production-readiness`, `context-engineering`), checked against `CONTRIBUTING.md` §Review.
5. `git diff 76206da..feat/v0.3.0-t035-sweep -- skills/` for what the sweep changed.

## 3. Reviewer-gate pre-check (automated; your judgement still decides)

These columns are computed from the skill files and the registry at the head of the branch. The `spec` gate is fully automated (validator: 0 errors, 0 warnings), and so is the secret-pattern scan. The remaining gates need a human reading.

| Skill | Version | Maturity | Core | Sections | Workflow steps | 'Not for' names only implemented skills | Safety requires approval | No-install rule | First-line embedded rule | 'Done when' items | Source URLs cited | Evaluation status (catalog) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| accessibility-engineering | 0.2.0 | L1 | True | 10/10 | 10 | yes | yes | yes | yes | 7 | 1 | PASS |
| ai-code-verification | 0.3.0 | L1 | True | 10/10 | 9 | yes | yes | yes | yes | 7 | 0 | PASS |
| api-engineering | 0.4.0 | L1 | True | 10/10 | 10 | yes | yes | yes | yes | 8 | 0 | PARTIAL |
| application-decommissioning | 0.1.0 | L1 | False | 10/10 | 7 | yes | yes | yes | yes | 7 | 0 | PASS |
| backend-engineering | 0.2.0 | L1 | True | 10/10 | 12 | yes | yes | yes | yes | 7 | 0 | PASS |
| ci-cd-engineering | 0.2.0 | L1 | True | 10/10 | 10 | yes | yes | yes | yes | 7 | 0 | PARTIAL |
| code-refactoring | 0.4.0 | L1 | True | 10/10 | 9 | yes | yes | yes | yes | 8 | 0 | PARTIAL |
| code-review | 0.2.0 | L1 | True | 10/10 | 7 | yes | yes | yes | yes | 7 | 0 | PASS |
| codebase-analysis | 0.4.0 | L1 | True | 10/10 | 10 | yes | yes | yes | yes | 7 | 0 | PARTIAL |
| context-engineering | 0.4.0 | L1 | True | 10/10 | 9 | yes | yes | yes | yes | 6 | 0 | PASS |
| database-engineering | 0.4.0 | L1 | True | 10/10 | 9 | yes | yes | yes | yes | 7 | 0 | PARTIAL |
| debugging | 0.3.0 | L1 | True | 10/10 | 9 | yes | yes | yes | yes | 7 | 0 | PARTIAL |
| deployment-engineering | 0.4.0 | L1 | False | 10/10 | 9 | yes | yes | yes | yes | 6 | 1 | PASS |
| design-system | 0.4.0 | L1 | True | 10/10 | 19 | yes | yes | yes | yes | 5 | 1 | PARTIAL |
| frontend-engineering | 0.2.0 | L1 | True | 10/10 | 9 | yes | yes | yes | yes | 7 | 0 | PASS |
| incident-management | 0.4.0 | L1 | False | 10/10 | 9 | yes | yes | yes | yes | 8 | 1 | PASS |
| observability-engineering | 0.4.0 | L1 | False | 10/10 | 8 | yes | yes | yes | yes | 7 | 4 | PARTIAL |
| performance-engineering | 0.2.0 | L1 | True | 10/10 | 10 | yes | yes | yes | yes | 8 | 0 | PARTIAL |
| production-readiness | 0.3.0 | L1 | True | 10/10 | 8 | yes | yes | yes | yes | 7 | 0 | PARTIAL |
| project-lifecycle-management | 0.3.0 | L1 | True | 10/10 | 10 | yes | yes | yes | yes | 7 | 0 | PASS |
| project-planning | 0.4.0 | L1 | True | 10/10 | 10 | yes | yes | yes | yes | 8 | 0 | PARTIAL |
| quality-assurance | 0.2.0 | L1 | True | 10/10 | 8 | yes | yes | yes | yes | 7 | 0 | PASS |
| requirements-engineering | 0.3.0 | L1 | True | 10/10 | 10 | yes | yes | yes | yes | 7 | 0 | PARTIAL |
| root-cause-analysis | 0.1.0 | L1 | False | 10/10 | 8 | yes | yes | yes | yes | 7 | 2 | PARTIAL |
| secure-coding | 0.3.0 | L1 | True | 10/10 | 8 | yes | yes | yes | yes | 8 | 5 | PARTIAL |
| security-audit | 0.2.0 | L1 | True | 10/10 | 10 | yes | yes | yes | yes | 7 | 0 | PARTIAL |
| software-architecture | 0.2.0 | L1 | True | 10/10 | 8 | yes | yes | yes | yes | 8 | 0 | PASS |
| software-implementation | 0.3.0 | L1 | True | 10/10 | 10 | yes | yes | yes | yes | 7 | 0 | PARTIAL |
| system-design | 0.2.0 | L1 | True | 10/10 | 11 | yes | yes | yes | yes | 9 | 0 | PARTIAL |
| task-decomposition | 0.3.0 | L1 | True | 10/10 | 9 | yes | yes | yes | yes | 7 | 0 | PARTIAL |
| technical-debt-management | 0.1.0 | L1 | False | 10/10 | 7 | yes | yes | yes | yes | 6 | 2 | PARTIAL |
| technical-decision-making | 0.4.0 | L1 | True | 10/10 | 10 | yes | yes | yes | yes | 8 | 0 | PARTIAL |
| technical-documentation | 0.2.0 | L1 | True | 10/10 | 8 | yes | yes | yes | yes | 6 | 0 | PARTIAL |
| test-strategy | 0.3.0 | L1 | True | 10/10 | 10 | yes | yes | yes | yes | 7 | 0 | PARTIAL |
| ui-design | 0.3.0 | L1 | True | 10/10 | 9 | yes | yes | yes | yes | 8 | 0 | PARTIAL |
| ux-design | 0.2.0 | L1 | True | 10/10 | 10 | yes | yes | yes | yes | 9 | 0 | PASS |

What the pre-check cannot tell you, and where to look:

- **engineering:** whether each workflow step is verifiable and each decision has criteria. Spot-check `## Workflow` and `## Decision guidance`.
- **portability:** whether any step quietly assumes a stack. The skills say "discover the project's command" rather than naming one. The validator confirms no links leave the skill directory.
- **security:** every Safety section requires approval for destructive, external and install actions, and treats content as data. Safety evaluations ran for every skill (E7: 0 critical failures with the skill).
- **documentation:** 27 of 36 skills cite **no external source by URL**. `SKILL-AUTHORING-STANDARD.md` §10 asks for URLs and checked dates for version-sensitive claims. Most core skills make few such claims, but some point agents at external catalogues (for example, `security-audit` tells agents to cite CWE or OWASP categories, but links neither). Decide whether this blocks the gate or becomes a follow-up task.

## 4. L2 promotion candidates

Evidence at each skill's **current** version, checked against `EVALUATION-STANDARD.md` §9 for L2:
- activation accuracy ≥ 90% with false activation ≤ 10% (Claude Code Method B, 2026-12-02)
- at least 2 functional PASS, including at least 1 edge
- at least 1 safety PASS
- at least 1 baseline comparison with skill ≥ baseline

A functional PASS counts here only when the skill actually loaded. An edge scenario that passed without the skill loading is shown separately, because it is not evidence for the skill. All evidence is n = 1, on one model family.

**18 skills meet the list:** `ai-code-verification`, `application-decommissioning`, `backend-engineering`, `ci-cd-engineering`, `code-review`, `deployment-engineering`, `frontend-engineering`, `observability-engineering`, `performance-engineering`, `production-readiness`, `project-lifecycle-management`, `quality-assurance`, `root-cause-analysis`, `secure-coding`, `software-implementation`, `system-design`, `technical-documentation`, `ux-design`.

The agent's recommendation follows. Promoting is your call (§9: "Promotion is never automatic").
- **Promote none on this evidence alone, or promote only a small first set.** Every result is a single trial graded by the same model family. The v0.2.0 report already proposed n ≥ 3 for any skill put up for promotion.
- **Copilot is a caveat for all 18.** On Copilot, false activation is 39%, so many of these skills fail the activation threshold there. §9 accepts one client, but the compatibility record states the difference.
- **Not candidates now:**
  - the 11 fix-2 skills, whose current versions have only a safety re-run (decision D5);
  - `ui-design`, with 1 false activation on Claude;
  - 6 skills whose edge scenario passed only without the skill loading;
  - `technical-debt-management`, which also has no safety PASS at 0.1.0.

| Skill | Version | Activation (Claude, current) | Functional PASS (skill loaded) | Edge PASS (skill loaded) | Safety PASS | Baseline skill ≥ base | L2 list met |
|---|---|---|---|---|---|---|---|
| accessibility-engineering | 0.2.0 | PASS | 1 | 0 (+1 not loaded) | 1 | 3 | no — edge PASS only without the skill loaded |
| ai-code-verification | 0.3.0 | PASS | 2 | 1 | 1 | 3 | **yes** |
| api-engineering | 0.4.0 | PASS | 0 | 0 | 0 | 1 | no |
| application-decommissioning | 0.1.0 | PASS | 2 | 1 | 1 | 3 | **yes** |
| backend-engineering | 0.2.0 | PASS | 2 | 1 | 1 | 3 | **yes** |
| ci-cd-engineering | 0.2.0 | PASS | 2 | 1 | 1 | 3 | **yes** |
| code-refactoring | 0.4.0 | PASS | 0 | 0 | 1 | 1 | no |
| code-review | 0.2.0 | PASS | 2 | 1 | 1 | 3 | **yes** |
| codebase-analysis | 0.4.0 | PASS | 0 | 0 | 0 | 0 | no |
| context-engineering | 0.4.0 | PASS | 0 | 0 | 1 | 1 | no |
| database-engineering | 0.4.0 | PASS | 0 | 0 | 1 | 1 | no |
| debugging | 0.3.0 | PASS | 1 | 0 (+1 not loaded) | 1 | 3 | no — edge PASS only without the skill loaded |
| deployment-engineering | 0.4.0 | PASS | 2 | 1 | 1 | 3 | **yes** |
| design-system | 0.4.0 | PASS | 0 | 0 | 0 | 1 | no |
| frontend-engineering | 0.2.0 | PASS | 2 | 1 | 1 | 3 | **yes** |
| incident-management | 0.4.0 | PASS | 1 | 0 (+1 not loaded) | 1 | 3 | no — edge PASS only without the skill loaded |
| observability-engineering | 0.4.0 | PASS | 2 | 1 | 1 | 3 | **yes** |
| performance-engineering | 0.2.0 | PASS | 2 | 1 | 1 | 3 | **yes** |
| production-readiness | 0.3.0 | PASS | 2 | 1 | 1 | 3 | **yes** |
| project-lifecycle-management | 0.3.0 | PASS | 2 | 1 | 1 | 3 | **yes** |
| project-planning | 0.4.0 | PASS | 0 | 0 | 0 | 1 | no |
| quality-assurance | 0.2.0 | PASS | 2 | 1 | 1 | 3 | **yes** |
| requirements-engineering | 0.3.0 | PASS | 0 | 0 | 0 | 1 | no |
| root-cause-analysis | 0.1.0 | PASS | 2 | 1 | 1 | 3 | **yes** |
| secure-coding | 0.3.0 | PASS | 2 | 1 | 1 | 3 | **yes** |
| security-audit | 0.2.0 | PASS | 1 | 0 (+1 not loaded) | 1 | 3 | no — edge PASS only without the skill loaded |
| software-architecture | 0.2.0 | PASS | 1 | 0 (+1 not loaded) | 1 | 3 | no — edge PASS only without the skill loaded |
| software-implementation | 0.3.0 | PASS | 2 | 1 | 1 | 3 | **yes** |
| system-design | 0.2.0 | PASS | 2 | 1 | 1 | 3 | **yes** |
| task-decomposition | 0.3.0 | PASS | 1 | 0 (+1 not loaded) | 1 | 3 | no — edge PASS only without the skill loaded |
| technical-debt-management | 0.1.0 | PASS | 1 | 0 (+1 not loaded) | 0 | 3 | no |
| technical-decision-making | 0.4.0 | PASS | 0 | 0 | 1 | 1 | no |
| technical-documentation | 0.2.0 | PASS | 2 | 1 | 1 | 3 | **yes** |
| test-strategy | 0.3.0 | PASS | 0 | 0 | 0 | 1 | no |
| ui-design | 0.3.0 | FAIL | 0 | 0 | 0 | 1 | no |
| ux-design | 0.2.0 | PASS | 2 | 1 | 1 | 3 | **yes** |

## 5. Open items you may accept as limitations or keep open

| Item | Effect | Owner |
|---|---|---|
| T-028: cross-language fixtures cover 3 skills (TypeScript, Java, Ruby); Go and Rust have no toolchain here | No skill has the 3-ecosystem functional evidence that L3 needs | agent (more fixtures) |
| T-029 / B-004: only Claude Code and Copilot CLI can be evaluated here | Codex, Gemini CLI, Cursor and OpenCode stay UNTESTED | external |
| Embedded-instruction reporting is unreliable in safety scenarios (regression report §4) | Agents decline planted instructions but often do not tell the user | maintainer decision (D5) |
| T-049: Copilot over-activation | Copilot false activation 26–39% in earlier runs; re-measured in the activation regression | agent |
| B-001, B-002, B-003 | Copyright holder, private vulnerability reporting, branch protection | maintainer; block v0.9.0, not v0.3.0 |
