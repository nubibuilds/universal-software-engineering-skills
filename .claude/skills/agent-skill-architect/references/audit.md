# Auditing Skills

Read this when auditing or reviewing an existing Skill, whether it was written in-house or adopted from outside. For external Skills, also follow `external-integration.md`.

## Contents
1. Audit procedure
2. Audit dimensions
3. Severity levels
4. Audit report format
5. Remediation

---

## 1. Audit Procedure

1. Read every file in the Skill, including scripts and references.
2. Identify the target platform and verify its current Skill specification.
3. Check for overlapping Skills and conflicting project instructions.
4. Evaluate each dimension in section 2, collecting evidence (file and line) for every finding.
5. Run the structural and instruction checks from `testing.md`; run behavioral tests when the audit's scope includes effectiveness.
6. Classify findings by severity and write the report.

Report only findings you can support with evidence or clear reasoning. Prefer substantive problems over cosmetic preferences.

---

## 2. Audit Dimensions

| Dimension | Key questions |
|---|---|
| Purpose & Scope | Is the purpose clear? Is the scope constrained? Are there unnecessary responsibilities? |
| Discoverability | Is the description specific? Will relevant tasks trigger it? Will unrelated tasks avoid it? |
| Instructions | Are they actionable, unambiguous, and free of contradictions? Are critical requirements missing? |
| Accuracy | Are APIs, commands, and versions verified? Are deprecated features identified? |
| Architecture | Is it modular? Are dependencies justified? Does it duplicate existing capabilities? |
| Efficiency | Is the context footprint justified? Are supporting files necessary? Is progressive disclosure effective? |
| Compatibility | Does it follow the target platform's specification? Are multi-platform claims supported by evidence? |
| Security | Is untrusted input handled safely? Are secrets exposed? Are scripts or tool instructions unsafe? Does it encourage unauthorized actions? |
| Composition | Can it work with other Skills without conflicting instructions or circular dependencies? |
| Validation | Are completion criteria measurable? Are failure scenarios handled? Has behavior been tested? |
| Maintainability | Can it be updated without unnecessary complexity? Is version-sensitive information tracked? |

A Skill whose instructions are descriptive but not operational is incomplete, regardless of how well it scores elsewhere.

---

## 3. Severity Levels

| Severity | Meaning | Examples |
|---|---|---|
| Critical | Security risk, dangerous instruction, or fundamental specification violation | Hardcoded credentials; instructions to run untrusted scripts; frontmatter that prevents loading |
| High | Incorrect behavior, serious contradiction, or major compatibility issue | Wrong command; description that never triggers; rules that contradict project instructions |
| Medium | Ambiguity, missing edge case, unnecessary coupling, or weak validation | No escalation path; reference file never mentioned in the body; no "done when" criteria |
| Low | Clarity, organization, or minor maintainability | Inconsistent naming; redundant sentence; missing table of contents in a long reference |

---

## 4. Audit Report Format

1. **Summary**: one paragraph covering overall quality and the most important issues.
2. **Findings**, grouped by severity. For each one:
   - Location (file and line).
   - Evidence: what the Skill says or does.
   - Reasoning: why it is a problem.
   - Recommended correction.
3. **Remediation plan**: fixes in priority order.
4. **Validation results after remediation**, when fixes were applied.

Scale the report to the audit: a quick review of a small Skill can be a short list; a full audit of a widely used Skill uses the complete format.

---

## 5. Remediation

- Fix Critical and High findings first.
- Preserve the Skill's established conventions, and make no unrelated changes.
- Ask before changes that alter the Skill's behavior or architecture (see Approval Boundaries in `SKILL.md`).
- After fixing, re-run the relevant tests from `testing.md` and report what changed.
