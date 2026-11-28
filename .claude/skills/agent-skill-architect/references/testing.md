# Testing Skills

Read this before validating a Skill. A structurally valid Skill is not necessarily an effective one, so run all three layers and report only what actually happened.

Scale the depth to the Skill's impact: a small fix may need only a structural check and one execution test; a new or widely used Skill needs every layer.

## Contents
1. Structural validation
2. Instruction validation
3. Behavioral validation (trigger, execution, baseline)
4. Recording results
5. Refinement loop

---

## 1. Structural Validation

Check:
- Frontmatter parses, and required fields are present.
- `name` follows the naming rules and matches the directory name.
- `description` is within the specification's length limit.
- No unsupported metadata fields for the target platform.
- Directory structure follows the target platform's conventions.
- Every relative link and referenced file exists; no broken links.
- Every file in the Skill is referenced from the body, or has a reason to exist.
- Scripts run on real input and exit non-zero on failure.

Prefer checking these with commands (for example, listing referenced paths and confirming each exists) over reading by eye.

---

## 2. Instruction Validation

Read the Skill as the executing agent would, and check:
- Activation conditions are clear.
- Every instruction is actionable: what to do, when, and how to verify it.
- No contradictory rules, and no unnecessary duplication.
- Inputs, outputs, boundaries, and non-goals are explicit.
- Error handling and escalation are defined.
- Every technical claim is verified or explicitly qualified.
- No conflict with project instructions (`CLAUDE.md`, `AGENTS.md`); where a conflict is intended, the Skill states which one wins.
- No critical requirement exists only in an optional reference.

---

## 3. Behavioral Validation

### 3.1 Trigger Test

Use the positive and negative requests collected during discovery (3–5 that should activate the Skill, 2–3 similar ones that should not).

For each request, judge whether the Skill's name and description **alone** would correctly activate it or leave it inactive. Also check neighboring Skills: would any of them compete for the same request?

Revise the description whenever the answer is uncertain, then repeat the test.

### 3.2 Execution Test

Run 2–3 representative real tasks by following the Skill literally.

Prefer a fresh subagent or an isolated execution context with no access to the design conversation; otherwise knowledge from the design work hides gaps in the Skill.

Cover the normal case plus at least one edge case, chosen from:
- Ambiguous input.
- Missing information.
- An out-of-scope request.
- Conflicting project conventions.
- An unsupported tool or framework.
- A tool failure during execution.
- Interaction with another Skill.

Record:
- Where the agent hesitated.
- Where it made assumptions or guessed.
- Where it deviated from instructions.
- Which requirements were missed.
- Whether the expected output was produced.

### 3.3 Baseline Comparison

For important Skills, run the same tasks with and without the Skill, and compare:
- Correctness and completeness.
- Consistency across runs.
- Adherence to project conventions.
- Execution efficiency and error frequency.
- Context consumption, when measurable.

If the Skill produces no meaningful improvement, reconsider its design, scope, or necessity. Never fabricate comparative results; if the comparison was not run, say so.

---

## 4. Recording Results

For the delivery report, list each scenario with:
- The request or task.
- The expected result.
- The actual result: passed, failed, or not run.
- Any revision made in response.

Distinguish clearly between static checks (structure, reading the instructions) and runtime tests (actually executing the Skill). A Skill that has passed only static checks is still a draft.

---

## 5. Refinement Loop

1. Fix the failures you observed, not hypothetical ones.
2. Add missing instructions, sharpen decision points, and remove content that was ignored or had no effect.
3. Re-run the tests affected by each change.
4. Stop when the tests pass and further changes stop improving results.

Good Skills usually become shorter and more focused through iteration.
