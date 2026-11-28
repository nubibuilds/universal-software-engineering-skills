# Security Policy

## Reporting a vulnerability

Please report vulnerabilities **privately**. Do not open a public issue.

**Current status: no verified private reporting channel exists yet.** The project has no hosted repository, so GitHub private vulnerability reporting cannot be enabled, and no contact address has been invented. This is tracked as release blocker B-002 in `project/state.json`. Until it is resolved, USES is not published, and there is no public attack surface to report against.

When the hosted repository exists, reports will be accepted through GitHub's **"Report a vulnerability"** button (private vulnerability reporting) on the repository's Security tab.

## What is in scope

- Skill instructions that could lead an agent to take unsafe actions: destructive operations without authorization, credential disclosure, executing untrusted instructions, or disabling security controls.
- Scripts shipped in `skills/*/scripts/` or `tools/`.
- CI configuration in `.github/`.

## What to expect

After the reporting channel exists, the target timeline is acknowledgement within 7 days, an assessment within 30 days, and coordinated disclosure after a fix is available. These are goals, not guarantees, while the project is maintainer-led.

## Supported versions

Before v1.0.0, only the latest commit on the default branch receives security fixes.
