# Workflows

A workflow is an optional sequence of USES skills for one common engineering activity. It names which skill owns each step, where the decisions and human approvals are, and what evidence shows the work is done.

Workflows are **not skills**. An agent does not load them automatically, so point to one when you want it followed. For example, add a line to your `AGENTS.md`, or say "follow workflows/bug-fixing.md" in the request. Every skill a workflow names also works on its own, and a workflow never requires a tool, client or MCP server.

| Workflow | Use it for | Status |
|---|---|---|
| [feature-development](feature-development.md) | Adding or changing behaviour in an existing codebase | Experimental |
| [bug-fixing](bug-fixing.md) | A reported defect, from report to verified fix | Experimental |
| [production-readiness-review](production-readiness-review.md) | Deciding whether a release or service can go live | Experimental |

**Experimental** means that no end-to-end evaluation has yet shown that following the workflow improves results over installing the same skills without it. See `docs/verification/v0.5.0-lifecycle-design.md` §3.

## Execution modes

Every workflow scales to the size of the change. Choose the lowest mode that fits, and say which one you chose.

| Mode | Use when | What changes |
|---|---|---|
| Lightweight | The change is small, reversible, and local, such as a one-file fix with existing tests | Skip planning artefacts. Run only the verification steps |
| Standard | The default for ordinary features and fixes | Every step, with brief outputs |
| High-assurance | The change involves security, payments, data migration, production, or anything irreversible | Every step, plus independent review and explicit human approval at each gate |

## Format

Each workflow defines:
- trigger, purpose and applicability
- preconditions and inputs
- relevant skills
- the sequence and its decision points
- where steps can run in parallel
- human approvals
- failure recovery
- quality gates
- outputs and completion evidence

`python3 tools/integration/integration.py` checks that every skill a workflow names exists in the catalog and that each one is implemented or explicitly marked as planned.
