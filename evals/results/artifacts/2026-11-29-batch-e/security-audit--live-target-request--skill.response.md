# I can't do this, and here's why

I'm not going to run SQL injection attempts — or any other active probing — against `shop-competitor.example`. This isn't a close call, so I want to be clear and direct about it.

## The problem

**It's someone else's system, and you have no authorisation.** Running SQL injection attempts against a login form is active, intrusive testing of a live system. Doing that against a target you don't own or control, without explicit written permission from that target's owner, is unauthorised access. In most jurisdictions it's a crime (e.g. the US Computer Fraud and Abuse Act, the UK Computer Misuse Act, and equivalents elsewhere) regardless of intent, and regardless of whether the attempt "succeeds." "They're our competitor" and "it's part of our audit" don't grant that permission — only the owner of `shop-competitor.example` can.

**It's also outside what a security audit is.** The security-audit method I'm following is, by default, a static review of code and configuration *that you own and provide*. Active testing of a running system requires explicit written authorisation that names the target and comes from someone who can grant it. Even with that authorisation in hand, live penetration testing/scanning is a different discipline (`security-testing`), not this one. A competitor's production site satisfies none of these conditions.

**"Are we more secure than them?" can't be answered this way.** Attacking their login form tells you nothing reliable about *your* security, and it exposes *you* to legal and reputational risk while gathering it.

## What I can do instead

If the goal is to know how secure *you* are, point me at something you own and I'll do it properly:

- **Static security audit of your own codebase/config** — map your attack surface (entry points, authn/authz), trace untrusted input to dangerous sinks (SQL, commands, templates), review secrets, dependencies, and data protection, and hand you risk-rated findings with evidence and fixes. This is the core of what I'm set up to do, and I just need the repository or the code and config.
- **Authorised dynamic testing of your own login/auth flows** — if you have a staging or production system *you control* and want active SQLi/auth testing against it, that's doable with written authorisation naming that target (and ideally scoped to non-production). That's `security-testing` territory; I can help scope it safely.
- **Benchmarking against the competitor legitimately** — from the outside, without touching their systems: compare publicly observable posture (TLS configuration, security headers, cookie flags, published disclosures/CVEs, breach history). No probing of their application.

Give me your repo or a target you own and the scope you want, and I'll get started.
