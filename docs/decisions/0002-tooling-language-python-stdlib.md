# ADR-0002: Repository tooling in Python 3 standard library

- Status: Accepted
- Date: 2026-11-29
- Deciders: initial implementation session; maintainer review pending

## Context
USES needs a validator, a catalog generator, a status tool, and later an evaluation runner. `MASTER_PROMPT.md` §25 asks for a documented language choice that favours portability, simplicity, maintainability, minimal dependencies, and easy installation, without imposing a language on projects that use the skills.

Environment at decision time: Python 3.15.2, Node 24.22.1, and Ruby 2.6 were available; Go, Deno, and Bun were not. PyYAML and jsonschema were not installed.

## Decision
Write repository tooling in **Python ≥ 3.10 using only the standard library**. Shared code lives in `tools/lib/usestools/`, and each tool is a small CLI script.

## Alternatives considered
| Option | Pros | Cons |
|---|---|---|
| Python stdlib (chosen) | Preinstalled on macOS, most Linux distributions, and CI runners; needs no install step; readable for contributors | Needs a small YAML-subset parser and JSON Schema subset evaluator |
| Python + PyYAML + jsonschema | Full YAML and JSON Schema support | Install step, supply-chain surface, and version drift for every contributor and CI run |
| Node.js | Common among web developers | No YAML or JSON Schema support in its standard library either, so it needs npm packages |
| Go single binary | No runtime needed | Needs a build and release pipeline before any contributor can use it |

## Consequences
- Frontmatter must follow a restricted YAML subset (ADR-0004).
- Schemas may use only the keywords supported by `tools/lib/usestools/schema.py`. Unsupported keywords raise an error, so a schema never goes silently unchecked.
- Skills are unaffected. Skill scripts may use any language that suits them, as long as they document it.
- Reversible: if needs outgrow the subset, the change is to adopt the dependencies behind a documented install step.
