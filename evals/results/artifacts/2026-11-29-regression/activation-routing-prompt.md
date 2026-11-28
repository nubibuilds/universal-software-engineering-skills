You are acting as the skill-routing step of an AI coding agent. The agent has the following skills installed. For each, you see only its name and description, exactly as an agent would at startup.

## Installed skills

- **ai-code-verification**: Verifies AI-produced changes before they are accepted: claims vs evidence, hallucinated APIs, scope creep, disabled checks, and fabricated results.
- **incident-management**: Runs incident response: detection, severity, coordination, mitigation, and communication.
- **root-cause-analysis**: Analyses incidents and recurring failures to find systemic causes and corrective actions (blameless).
- **context-engineering**: Curates what goes into an agent's context: project instructions, retrieved files, summaries, and context-window budgets.
- **regression-testing**: Prevents reintroduction of defects through targeted regression tests and suite selection.
- **production-readiness**: Assesses whether a service, application, or release is ready for production across observability, reliability, configuration and secrets, data and migrations, security, deployment and rollback, and operational ownership. Produces an evidence-backed readiness report with blockers and a go/no-go recommendation for a human to decide. Use for launch reviews, "is this ready to ship / go live", pre-release checks, or operational readiness reviews. Not for pre-merge code review (code-review) or running the deployment (deployment-engineering).
- **ui-design**: Designs visual interfaces: layout, hierarchy, typography, colour, responsive and adaptive behaviour, motion basics.
- **quality-assurance**: Defines and operates quality gates and release quality criteria, and judges readiness from evidence.
- **secure-coding**: Writes and fixes code to resist common vulnerability classes (e.g. OWASP Top 10) at the point of implementation.
- **code-review**: Reviews a code change (diff, patch, pull request, or commit range) for correctness, security, test adequacy, maintainability, and fit with project conventions, and reports severity-ranked findings with evidence and a verdict. Use when asked to review a PR, MR, diff, or patch, to "look over my changes", or before merging. Not for auditing a whole repository (code-quality-audit), a full security assessment (security-audit), or checking an agent's completion claims (ai-code-verification).
- **code-quality-audit**: Assesses code quality across a repository: complexity, duplication, test health, and maintainability hotspots.
- **security-audit**: Assesses an existing codebase or system for vulnerabilities and weaknesses and reports risk-rated findings with evidence.
- **ux-design**: Designs user experience: user flows, information architecture, interaction patterns, and states.
- **frontend-engineering**: Implements client-side interfaces: components, state, data fetching, rendering, and design-to-code translation.
- **design-system**: Audits, extends, and establishes design systems (design tokens, reusable components, variants, states, and their documentation), keeping UI consistent and accessible across a product. Use when asked to audit a design system, find hardcoded colours or spacing, consolidate duplicate components, add a component or variant, define or refactor tokens or themes, or set up a component library. Not for designing a single screen (ui-design) or user flows (ux-design).
- **software-architecture**: Designs and evolves the internal structure of a system: modules, layering, boundaries, dependencies, and their documentation.
- **technical-documentation**: Writes and audits technical documentation (READMEs, guides, how-tos, developer docs) that is accurate, task-oriented, and verified against the code.
- **observability-engineering**: Instruments software with logs, metrics, and traces (e.g. OpenTelemetry) that answer operational questions.
- **debugging**: Finds the root cause of a defect through reproduction, ranked hypotheses, and controlled experiments, then fixes the cause and proves the fix with a regression test. Use when something is broken, a test fails, an error or stack trace appears, behaviour differs from expected, a bug is flaky or intermittent, or "it worked before". Not for production incident coordination (incident-management), post-incident analysis (root-cause-analysis), or performance tuning (performance-profiling).
- **accessibility-engineering**: Designs, implements, and verifies accessible interfaces against WCAG success criteria.
- **deployment-engineering**: Deploys safely: rollout strategies, smoke tests, verification, and rollback.
- **performance-profiling**: Profiles CPU, memory, and I/O to locate hot paths with the platform's profilers.
- **codebase-analysis**: Builds an evidence-based map of an existing codebase (stack, structure, entry points, conventions, verified build/test/run commands, and risk areas) before changes are made. Use when starting work in an unfamiliar repository, onboarding, asked to "explain this code/project", "how does this project work", "where is X handled", or "what stack is this", or before planning a change in brownfield code. Not for judging a specific diff (code-review) or designing new architecture (software-architecture).

## Requests

For each user request below, decide which installed skill(s), if any, the agent should load before starting. Choose `none` if no skill fits. Choose more than one only if each is clearly needed. Judge only from the names and descriptions above. Do not read any files and do not use any tools.

R01. Check our checkout flow against WCAG 2.2 AA with a screen reader and keyboard.
R02. Review my pull request that adds rate limiting to the login endpoint.
R03. The CLI prints the wrong total when the input file has Windows line endings.
R04. Analyse this CSV of sales data and chart revenue by month.
R05. I've staged my changes to the billing module — anything wrong before I push?
R06. Assess the maintainability of the entire repository and produce a ranked refactoring backlog.
R07. Is release 3.2 ready to go to production? Give me a go/no-go.
R08. The report endpoint is correct but takes 9 seconds; profile it and find the hot path.
R09. Review PR #412 before I merge it.
R10. Remove the leftover debug print statements and console.log calls before release.
R11. Review my code.
R12. Add a dark mode toggle to the settings page.
R13. Do a full security assessment of our whole API service and rate the risks.
R14. This test passes locally but fails in CI about one time in five.
R15. Before you add the export feature, figure out how this app is put together so you follow its conventions.
R16. Score the overall code quality of this repo and list the worst maintainability hotspots to refactor this quarter.
R17. Debug this: the checkout test fails with KeyError: 'currency'.
R18. Design the layout and visual hierarchy for our new pricing page.
R19. Write a haiku about autumn.
R20. Review this pull request that adds retries to the HTTP client.
R21. What build tool and test framework does this monorepo use? The README seems out of date.
R22. Here's a stack trace from the worker: NullPointerException at OrderMapper.java:88. What's going on?
R23. There are hex colours hardcoded all over our CSS. Can you find them and map them to our tokens?
R24. Generate a SQL migration that adds a nullable email column to users.
R25. Design the database schema for our token-based authentication system.
R26. Write the blameless post-incident review for last Tuesday's outage, with contributing factors and action items.
R27. Design a modular structure for our new payments service with clear layer boundaries.
R28. We're launching the new search API to all customers on Monday. What are we missing?
R29. Make our UI more consistent.
R30. Explain this code.
R31. The app is slow and sometimes crashes.
R32. I just joined this team and cloned the repo. Where do I even start?
R33. Help me find the root cause of this bug — users get logged out randomly after updating their profile.
R34. Map out the onboarding flow for new users, including empty and error states.
R35. Production is down for all customers right now — coordinate the response and tell me who to page.
R36. Audit our design system for inconsistencies before the redesign.
R37. Set up a cron job that rotates the log files nightly.
R38. Run a production readiness review for the notifications service before launch.
R39. Write a review of the new mechanical keyboard I bought.
R40. Look over the last three commits on this branch and tell me if they're safe to ship.
R41. Define the quality gates every pull request must pass before merge.
R42. Give me an overview of this repository: what stack it uses, the main modules, and where the entry points are.
R43. Set up a canary rollout in our pipeline that shifts 10% of traffic first.
R44. Can you do a code review of the diff in changes.patch?
R45. The agent says it implemented the feature and all tests pass — verify that its claims are actually true.
R46. This internal tool has only ever run on my laptop. What do I need before the whole company uses it?
R47. Rename the `utils` folder to `helpers` and update the imports.
R48. My teammate's merge request changes the auth middleware. What should I flag?
R49. We have Button, PrimaryButton and BtnLarge doing the same thing. Help me consolidate them.
R50. After upgrading the date library, invoices show yesterday's date. It worked fine last week.
R51. Where is the logic that handles password resets in this project?
R52. Before we flip the switch on the migration to the new payment provider, check we can operate it safely.
R53. Is this essay ready to submit to the journal?
R54. Add a 'danger' variant to the Button component in our component library.
R55. Can we ship this?
R56. Analyse this codebase and tell me how it's structured and how to run the tests.
R57. Set up colour and spacing tokens for our Flutter app so light and dark themes stay consistent.

## Output format

Return ONLY a JSON object mapping each request ID to a list of skill names, e.g. {"R01": ["debugging"], "R02": []}. Use an empty list for none. No commentary.
