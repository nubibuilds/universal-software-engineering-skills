# Security Policy

## Reporting a vulnerability

Please report vulnerabilities **privately**. Do not open a public issue.

Use GitHub private vulnerability reporting: open the repository's **Security** tab and choose **"Report a vulnerability"** ([direct link](https://github.com/nubibuilds/universal-software-engineering-skills/security/advisories/new)). Only the maintainer can read the report. The channel has been enabled since 2026-12-03 (verified through the GitHub API). No e-mail contact is offered.

## What is in scope

- Skill instructions that could lead an agent to take unsafe actions: destructive operations without authorization, credential disclosure, executing untrusted instructions, or disabling security controls.
- Scripts shipped in `skills/*/scripts/` or `tools/`.
- CI configuration in `.github/`.

## What to expect

The target timeline is acknowledgement within 7 days, an assessment within 30 days, and coordinated disclosure after a fix is available. These are goals, not guarantees, while the project is maintainer-led.

## Supported versions

Before v1.0.0, only the latest commit on the default branch receives security fixes.
