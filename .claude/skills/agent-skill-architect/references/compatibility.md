# Multi-Platform Compatibility

Read this when a Skill targets more than one agent platform, or a platform other than the one in use.

Default to a single target platform. Add others only when the user asks for them or there is an explicit justification.

## Contents
1. Platforms and differences
2. What to verify per platform
3. Structuring a multi-platform Skill
4. Compatibility status and reporting

---

## 1. Platforms and Differences

Relevant ecosystems include Claude Code, Gemini CLI, OpenAI Codex, Cursor, Antigravity, and other agentic coding environments.

Never assume they share one specification. They can differ in:
- Discovery paths and directory conventions.
- Required and optional metadata.
- Activation and triggering behavior.
- How supporting files are loaded.
- Script execution capabilities.
- Tool and MCP integration.
- Permission and security models.

Specifications change. Verify each platform's **current** documentation before writing, and record the source and date for platform-specific claims.

---

## 2. What to Verify per Platform

For every target, confirm:
- [ ] Skill discovery mechanism and path(s).
- [ ] Required metadata fields and their constraints.
- [ ] Supported optional metadata.
- [ ] Activation behavior (automatic, explicit invocation, or both).
- [ ] Reference loading behavior.
- [ ] Script execution support.
- [ ] Tool and MCP integration.
- [ ] Permission and security model.
- [ ] Known limitations.

---

## 3. Structuring a Multi-Platform Skill

Keep reusable knowledge in one place, and create platform-specific variants only where real differences exist.

- When platforms differ only in metadata or discovery path, keep **one** Skill and document the per-platform installation path or metadata. Do not duplicate the whole Skill.
- When platforms genuinely need different instructions or capabilities, separate shared content from platform-specific parts. One conceptual layout:

```
skill-knowledge/
├── core/              # shared instructions, references, examples, workflows
└── adapters/
    ├── claude/
    ├── gemini/
    ├── codex/
    ├── cursor/
    └── antigravity/
```

This layout is optional. Create an adapter only for a platform that actually needs one.

Do not force identical behavior on platforms whose capabilities differ; document the adaptation instead.

---

## 4. Compatibility Status and Reporting

Report each target with one status:

| Status | Meaning |
|---|---|
| Verified | Runtime-tested in that environment |
| Specification-compatible | Conforms to the verified specification but has not been runtime-tested |
| Partial | Some capabilities require adaptation (list them) |
| Unsupported | Required functionality is unavailable |

For each target, the report lists the status, the specification source checked, any adaptations made, and unsupported capabilities.

Never claim universal compatibility without evidence. "Specification-compatible" is not "Verified".
