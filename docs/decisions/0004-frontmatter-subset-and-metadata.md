# ADR-0004: Frontmatter subset and minimal skill metadata

- Status: Accepted
- Date: 2026-11-29
- Deciders: initial implementation session; maintainer review pending

## Context
The Agent Skills specification (checked 2026-11-29) defines `name`, `description`, `license`, `compatibility`, `metadata` (a map from strings to strings), and the experimental `allowed-tools`. The name and description of every installed skill are loaded into every session, and copies of skills must work standalone.

## Decision
- Frontmatter uses a YAML subset: one-line scalars and a single nested `metadata` map. Every accepted document is also valid YAML in which every value is a string. (Amended 2026-11-29: the foundation verification found plain values that YAML rejects or reads as non-strings; these must now be quoted.)
- USES requires `license: Apache-2.0` and `metadata.version`, `metadata.category`, and `metadata.scope`. All other ecosystem metadata stays in the registry.
- Core skills must not set `allowed-tools` (experimental and client-specific) or `compatibility` (core skills need only a standard client).
- Fields outside the specification are rejected.

## Consequences
Activation cost and drift between files stay low. Skills carry only the metadata they need when copied alone. Client-specific permissions go in adapters.
