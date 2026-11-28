# Security Policy

## Reporting a vulnerability

Please report vulnerabilities **privately**. Do not open a public issue.

**Current status: no verified private reporting channel exists yet.** The repository is public on GitHub, but GitHub private vulnerability reporting is not enabled (checked 2026-11-29), and no contact address has been invented. This is tracked as blocker B-002 in `project/state.json`.

Once private vulnerability reporting is enabled, reports will be accepted through the **"Report a vulnerability"** button on the repository's Security tab. Until then, if you find a vulnerability, open a public issue that asks for a private contact. Do not include any details of the vulnerability in that issue.

## What is in scope

- Skill instructions that could lead an agent to take unsafe actions: destructive operations without authorization, credential disclosure, executing untrusted instructions, or disabling security controls.
- Scripts shipped in `skills/*/scripts/` or `tools/`.
- CI configuration in `.github/`.

## What to expect

After the reporting channel exists, the target timeline is acknowledgement within 7 days, an assessment within 30 days, and coordinated disclosure after a fix is available. These are goals, not guarantees, while the project is maintainer-led.

## Supported versions

Before v1.0.0, only the latest commit on the default branch receives security fixes.
