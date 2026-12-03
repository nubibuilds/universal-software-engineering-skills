# Authoring Skills

Read this before writing or editing any `SKILL.md`, frontmatter, or script.

## Contents
1. Classification and boundaries
2. Directory structure
3. Frontmatter
4. Description engineering
5. Body template
6. Writing standards
7. Script standards
8. Skill registry

---

## 1. Classification and Boundaries

Classify every Skill by its primary responsibility.

| Category | Responsibility |
|---|---|
| Engineering | General software engineering practices |
| Framework | Framework-specific knowledge |
| Architecture | Architecture design and evaluation |
| Workflow | Multi-step engineering processes |
| Tooling | Tools, MCP, scripts, and integrations |
| Quality | Testing, debugging, and code review |
| Documentation | Technical documentation and standards |
| Security | Secure development and security validation |
| DevOps | CI/CD, infrastructure, and deployment |

A Skill may have secondary categories, but only one primary responsibility.

Decide whether the Skill is standalone, an extension of an existing Skill, composable with others, workflow-oriented, reference-oriented, or tool-integrated.

Every Skill states:
- What it handles, and what it does not.
- Required inputs and expected outputs.
- Dependencies.
- When another Skill should be used instead.
- When human intervention is required.

---

## 2. Directory Structure

```
skill-name/
├── SKILL.md        # required
├── references/     # long docs, read when the body points to them
├── examples/       # sample inputs/outputs, when format matters
├── scripts/        # executable, deterministic logic
└── assets/         # templates, boilerplate, files to copy
```

This is a guideline, not a template. Create only folders that hold real content, and leave out README, CHANGELOG, and empty folders unless the ecosystem or user requires them.

| Content | Location |
|---|---|
| Steps, rules, decisions, completion criteria | `SKILL.md` body |
| Exact, repeatable logic | `scripts/` |
| Long docs (schemas, internal APIs, style guides) | `references/` |
| Templates, boilerplate, sample files | `assets/` or `examples/` |

Discovery paths differ by platform, and some platforms read several locations. Verify the target platform's current path before writing; see `compatibility.md` for multiple targets.

---

## 3. Frontmatter

Every `SKILL.md` follows the target ecosystem's current specification. The portable Agent Skills format requires at least:

```yaml
---
name: database-migration
description: Creates and validates database migrations. Use when the database schema changes or the user requests a migration.
---
```

- `name`: lowercase letters, digits, and hyphens; no leading, trailing, or consecutive hyphens; matches the directory name; within the specification's length limit; specific (`run-db-migration`, not `helper`).
- `description`: states what the Skill does and when to use it, written in third person, within the specification's length limit.

**Platform-specific metadata:**
- Verify every additional field against the target platform's current specification.
- Do not assume optional fields are universally supported, and add no unsupported metadata.
- Keep standard Skill metadata separate from platform-specific tool permissions or execution settings.

---

## 4. Description Engineering

The description is the most important field. Agents often decide whether to load a Skill from its name and description alone, so the body never gets read if the description fails.

A description communicates:
1. What the Skill does.
2. When it should be used.
3. Trigger keywords and situations: words users actually say, file names and extensions, tool names.
4. Scope boundaries when a neighboring Skill could compete ("Not for …").

```
❌ Helps with databases.

✅ Creates and applies Prisma migrations in this repository, including
   client generation and development reseeding. Use when schema.prisma
   changes, a model or column is added, or the user mentions "migration",
   "migrate", or "DB schema". Not for ad-hoc data queries.
```

Check every description against the positive and negative requests from discovery. See the trigger test in `testing.md`.

---

## 5. Body Template

Adapt this to the Skill's complexity, and drop sections that add nothing.

````markdown
# <Skill Title>

## When to use
One or two sentences of context. State the scope and non-goals.

## Steps
1. Imperative step with the exact command:
   `pnpm prisma migrate dev --name <short_description>`
2. Explicit decision point:
   "If the migration drops a column, stop and ask for approval; otherwise continue."
3. Verification: the command that must pass.
   `pnpm test -- db`

## Rules and pitfalls
- What not to do, with a one-line reason.
  Example: "Do not edit generated migration files; they are applied as-is in CI."

## Supporting files
- For schema conventions, read `references/schema-notes.md`.
- To validate, run `python scripts/validate.py <path>`.

## Escalate when
- Required input is missing and cannot be found in the repo.
- The change is destructive or affects production data.

## Done when
- The migration applies cleanly, the client is regenerated, and tests pass.
````

Every supporting file must be referenced from the body, together with **when** to read or run it. A file that is never referenced will never be used.

---

## 6. Writing Standards

- Use direct imperative language ("Run…", "Check…").
- Give a short reason for important rules instead of repeating emphasis words.
- Provide concrete input→output examples when output format matters.
- Recommend one default; mention alternatives only for special cases.
- Use paths relative to the Skill directory, with forward slashes.
- Keep references one level deep from `SKILL.md`. Give long reference files a table of contents.
- Avoid fast-expiring information unless it is pinned to a verified version.
- Keep the main body focused, generally under 500 lines, unless complexity clearly justifies more.

---

## 7. Script Standards

Scripts must:
- Run as-is, with no edits required.
- Print clear error messages and exit non-zero on failure.
- Handle their own error cases instead of leaving them to the agent.
- Avoid unnecessary dependencies, and document how to install any that are unavoidable.
- Contain no secrets or credentials.

The body states whether the agent should **run** a script or **read** it as reference. Run every new script on real input before calling it validated.

---

## 8. Skill Registry

When managing a collection of Skills, keep a discoverable registry only if it provides practical value. It may list each Skill's name, primary category, description, activation conditions, dependencies, supported platforms, version, and maintenance status.

Do not create a registry for a single Skill or for a small collection that is manageable without one.
