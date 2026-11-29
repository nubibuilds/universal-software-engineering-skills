You are acting as the skill-routing step of an AI coding agent. The agent has the following skills installed. For each, you see only its name and description, exactly as an agent would at startup.

## Installed skills

- **security-testing**: Designs and runs security tests (static, dynamic, fuzzing) within authorised scope.
- **context-engineering**: Curates what goes into an AI agent's context (project instruction files such as AGENTS.md, retrieved files, summaries, and handoff notes) so that it is accurate, minimal, verified against the repository, free of secrets, and within the context budget. Use when writing or improving agent instruction files, preparing context for a task or handoff, summarising a long session, or diagnosing an agent that ignores or misreads instructions. Not for understanding a codebase for a human (codebase-analysis) or writing product prompts for LLM features (prompt-engineering).
- **secrets-management**: Handles secrets safely: storage, injection, rotation, detection, and leak response.
- **reliability-engineering**: Defines and manages reliability: SLIs, SLOs, error budgets, and toil reduction.
- **performance-profiling**: Profiles CPU, memory, and I/O to locate hot paths with the platform's profilers.
- **task-decomposition**: Breaks one feature, change, or fix into small, ordered tasks grounded in the actual code, each independently verifiable, with acceptance criteria, a verification step, and dependencies, plus a coverage check against the acceptance criteria. Use when asked to break down, split, or slice a ticket or feature, plan implementation steps, or before starting a change too large for one review. Not for multi-milestone plans (project-planning) or writing the requirements (requirements-engineering).
- **code-review**: Reviews a code change (diff, patch, pull request, or commit range) for correctness, security, test adequacy, maintainability, and fit with project conventions, and reports severity-ranked findings with evidence and a verdict. Use when asked to review a PR, MR, diff, or patch, to "look over my changes", or before merging. Not for auditing a whole repository (code-quality-audit), a full security assessment (security-audit), or checking an agent's completion claims (ai-code-verification).
- **design-system**: Audits, extends, and establishes design systems (design tokens, reusable components, variants, states, and their documentation), keeping UI consistent and accessible across a product. Use when asked to audit a design system, find hardcoded colours or spacing, consolidate duplicate components, add a component or variant, define or refactor tokens or themes, or set up a component library. Not for designing a single screen (ui-design) or user flows (ux-design).
- **quality-assurance**: Defines and operates quality gates and release quality criteria, then judges merge or release readiness strictly from collected evidence (test results, defect status, checks run), reporting each gate as pass, fail, or not run without ever inferring a pass. Use when setting up definition-of-done or release criteria, deciding whether a build or release meets its quality bar, triaging open defects for release, or reporting quality status. Not for choosing what and how to test (test-strategy) or operational go-live readiness (production-readiness).
- **runbook-authoring**: Writes operational runbooks with verifiable steps, decision points, and rollback.
- **database-migration**: Plans and applies schema migrations safely: reversibility, zero-downtime patterns, and data backfills.
- **technical-research**: Researches technologies, APIs, and standards from authoritative sources and reports verified, cited findings.
- **accessibility-engineering**: Designs, implements, and verifies accessible interfaces against WCAG success criteria, combining code inspection, computed contrast, keyboard and screen-reader checks, and automated scans, and reports each issue with the criterion, evidence, and fix. Use when auditing or fixing accessibility (a11y), making a component keyboard or screen-reader usable, checking colour contrast, or answering whether something meets WCAG. Not for general visual design (ui-design) or flow design (ux-design).
- **regression-testing**: Prevents reintroduction of defects through targeted regression tests and suite selection.
- **api-engineering**: Designs and evolves API contracts (resources and operations, request and response schemas, error model, pagination, idempotency, versioning, and backward compatibility), written in the project's contract format (for example OpenAPI, AsyncAPI, GraphQL SDL, protobuf) and checked for breaking changes against existing consumers. Use when designing a new endpoint or API, changing an existing one, adding versioning, defining errors or pagination, or asking whether a change is breaking. Not for implementing the server logic (backend-engineering) or writing reference documentation (api-documentation).
- **contract-testing**: Verifies API and message contracts between producers and consumers.
- **system-design**: Designs the runtime shape of a system (components and services, data stores, synchronous and asynchronous communication, capacity estimates, scaling, and behaviour under partial failure), starting from quantified requirements and documenting trade-offs. Use when designing a new system or feature that spans components, choosing how parts communicate and store data, planning for load or growth, or asking what happens when a dependency fails. Not for code-level module structure (software-architecture) or consensus and ordering internals (distributed-systems).
- **performance-engineering**: Improves performance with evidence by setting a measurable budget, measuring a reproducible baseline, locating the bottleneck by profiling or analysis, changing one thing at a time, and verifying the gain (and that behaviour is unchanged) against the same benchmark. Use when something is slow, uses too much CPU or memory, needs a latency or throughput target, or when asked to optimise or speed up code, queries, or pages. Not for capacity forecasting (capacity-planning) or measured database query-plan tuning in depth (database-optimization).
- **technical-documentation**: Writes and audits technical documentation (READMEs, setup guides, how-tos, contributor and developer docs) that is task-oriented, matched to its audience, and verified against the actual code, commands, and configuration, flagging every statement that could not be checked. Use when writing or updating a README, getting-started guide, how-to, or developer docs, or when asked whether existing docs are accurate or complete. Not for API reference generation (api-documentation), operational runbooks (runbook-authoring), or architecture views (software-architecture).
- **software-supply-chain-security**: Secures the software supply chain: provenance, SBOMs (SPDX, CycloneDX), pinning, and build integrity (SLSA).
- **software-implementation**: Implements a feature, fix, or change in small verified increments that follow the project's existing conventions, staying within the requested scope and proving each step with the project's own build and test commands. Use when asked to implement, build, add, change, or wire up functionality, make a ticket work, or write the code for an agreed design. Not for layer-specific concerns (frontend-engineering, backend-engineering), behaviour-preserving restructuring (code-refactoring), or finding a defect's cause (debugging).
- **security-audit**: Assesses an existing codebase or system for security vulnerabilities and weaknesses within an agreed, authorised scope, mapping the attack surface, tracing untrusted data and access checks, reviewing configuration, secrets, and dependencies, and reporting risk-rated findings with evidence, confidence, and remediation. Use when asked for a security audit, security assessment, vulnerability review, or "how secure is this?" for a repository or service. Not for securing code while writing it (secure-coding) or reviewing one change (code-review).
- **distributed-systems**: Handles consistency, consensus, partial failure, and ordering in distributed systems.
- **dependency-management**: Adds, upgrades, audits, and removes third-party dependencies using the project's package manager.
- **frontend-engineering**: Implements client-side interfaces (components, client state, data fetching, forms, routing, and design-to-code translation) using the project's existing framework, components, and tokens, with every loading, error, and empty state handled and accessibility built in. Use when building or changing UI components, pages, forms, client-side data loading, or turning a design into code in a web, mobile, or desktop client. Not for visual design decisions (ui-design), design-system governance (design-system), or frontend performance tuning (frontend-performance).
- **code-refactoring**: Improves code structure without changing observable behaviour, by establishing a safety net of tests first and then applying small, named, reversible transformations, verifying after each one. Use when asked to refactor, clean up, simplify, extract, rename, deduplicate, or untangle code, or to make code easier to change before a feature. Not for adding or changing behaviour (software-implementation), multi-team modernisation programmes (legacy-modernization), or deciding target module structure (software-architecture).
- **technical-debt-management**: Identifies, prioritises, and schedules technical debt and maintenance work.
- **domain-modeling**: Models the business domain: entities, invariants, bounded contexts, and ubiquitous language.
- **risk-management**: Identifies, rates, and tracks project and technical risks with owners and mitigations.
- **release-engineering**: Manages versioning, changelogs, release notes, and release governance.
- **test-strategy**: Decides what to test, at which level (unit, integration, contract, end-to-end, manual), and how much, based on risk and the project's existing tooling, and designs maintainable test automation including test data and flakiness controls. Use when planning tests for a feature or system, assessing whether coverage is adequate, rebalancing a slow or flaky suite, or asking "how should we test this?". Not for defining release gates (quality-assurance) or debugging one failing test (debugging).
- **architecture-review**: Evaluates an existing or proposed architecture against quality attributes and risks.
- **data-migration**: Moves data between systems or formats with validation, reconciliation, and rollback.
- **database-optimization**: Diagnoses and improves database performance using query plans and measured evidence.
- **ai-code-verification**: Verifies work produced by an AI coding agent before it is accepted, by checking each claim in its report against the diff and fresh command output, and by hunting AI-specific failure modes such as hallucinated APIs, weakened or deleted tests, disabled checks, scope creep, fabricated results, and unfinished work presented as done. Use when an agent says it finished, fixed, or tested something, before merging agent-generated changes, or when asked whether an AI's work is real. Not for general change review (code-review) or debugging (debugging).
- **legacy-modernization**: Plans and executes incremental modernisation of legacy systems with risk control.
- **multi-agent-coordination**: Coordinates multiple agents: task ownership, isolation (e.g. worktrees), handoffs, and integration.
- **data-modeling**: Designs logical and physical data models: entities, relationships, normalisation, and access patterns.
- **codebase-analysis**: Builds an evidence-based map of an existing codebase (stack, structure, entry points, conventions, verified build/test/run commands, and risk areas) before changes are made. Use when starting work in an unfamiliar repository, onboarding, asked to "explain this code/project", "how does this project work", "where is X handled", or "what stack is this", or before planning a change in brownfield code. Not for judging a specific diff (code-review) or designing new architecture (software-architecture).
- **threat-modeling**: Identifies threats to a design and the mitigations required (e.g. STRIDE-style analysis).
- **product-discovery**: Frames the problem, users, value, and feasibility before solution work begins.
- **capacity-planning**: Forecasts capacity needs from load, growth, and headroom requirements.
- **code-quality-audit**: Assesses code quality across a repository: complexity, duplication, test health, and maintainability hotspots.
- **ci-cd-engineering**: Designs and maintains CI/CD pipelines that build, test, and deliver software reproducibly, with least-privilege permissions, pinned third-party actions or images, safe secrets handling, required checks as gates, caching, and fast feedback, in the project's existing CI system. Use when creating or fixing a pipeline or workflow, speeding up CI, adding a check or deployment stage, or hardening pipeline security. Not for deployment rollout strategy (deployment-engineering) or release versioning and changelogs (release-engineering).
- **debugging**: Finds the root cause of a defect through reproduction, ranked hypotheses, and controlled experiments, then fixes the cause and proves the fix with a regression test. Use when something is broken, a test fails, an error or stack trace appears, behaviour differs from expected, a bug is flaky or intermittent, or "it worked before". Not for production incident coordination (incident-management), post-incident analysis (root-cause-analysis), or performance tuning (performance-profiling).
- **requirements-engineering**: Turns a feature request, ticket, or stakeholder ask into numbered functional and non-functional requirements with testable acceptance criteria, labelled assumptions, ranked open questions, and traceability to the source. Use when asked to write or refine requirements, user stories, acceptance criteria, or a spec, or when a request is too vague or contradictory to build. Not for problem discovery or feasibility (product-discovery) or splitting work into tasks (task-decomposition).
- **ui-design**: Designs the visual interface of a screen or component, covering layout, visual hierarchy, spacing, typography, colour, responsive behaviour, and visual states, using the project's existing tokens and components and checking contrast numerically. Use when laying out a page, making a screen look consistent or clearer, adapting a view to mobile, choosing colours or type, or styling states. Not for user flows and information architecture (ux-design) or building and auditing the token and component library (design-system).
- **api-documentation**: Produces API reference and usage docs from contracts, with runnable examples.
- **software-architecture**: Designs and evolves the internal structure of a codebase or service (modules, layers, boundaries, allowed dependency directions, and their documentation (for example C4 views)), recovered from the actual code and checked with dependency evidence. Use when structuring a new system, deciding where code belongs, untangling cyclic or leaky dependencies, planning an incremental restructure, or documenting architecture. Not for runtime topology across services (system-design) or reviewing an existing architecture (architecture-review).
- **technical-decision-making**: Structures a technical decision by framing the question and constraints, comparing real options (including the status quo) against criteria fixed before scoring, citing evidence, assessing reversibility, recommending one option, and recording it as an architecture decision record (ADR). Use when choosing between libraries, frameworks, databases, services, or approaches, weighing trade-offs, or writing an ADR. Not for designing the architecture itself (software-architecture, system-design).
- **deployment-engineering**: Deploys safely: rollout strategies, smoke tests, verification, and rollback.
- **backend-engineering**: Implements server-side behaviour (business rules, input validation, persistence access, transactions, background jobs, and integrations) that is correct under concurrency, failure, and retries, following the service's existing patterns. Use when building or changing endpoints' logic, services, domain rules, data access, scheduled or queued jobs, or calls to external systems on the server. Not for designing the API contract (api-engineering), designing schemas (database-engineering), or the general change procedure alone (software-implementation).
- **state-management**: Designs application state: ownership, synchronisation, caching, and consistency.
- **prompt-engineering**: Designs prompts and instructions for LLM features and agents with testable behaviour.
- **observability-engineering**: Instruments software with logs, metrics, and traces (e.g. OpenTelemetry) that answer operational questions.
- **secure-coding**: Writes and fixes code so it resists common vulnerability classes (OWASP Top 10 categories such as injection, broken access control, insecure deserialisation, SSRF, secrets exposure) at the point of implementation, by tracing every untrusted input to its sinks and applying the project's vetted controls. Use when writing or changing code that handles user input, files, URLs, queries, authentication, authorisation, secrets, or crypto, or when fixing a reported vulnerability. Not for assessing a whole system's security posture (security-audit).
- **production-readiness**: Assesses whether a service, application, or release is ready for production across observability, reliability, configuration and secrets, data and migrations, security, deployment and rollback, and operational ownership. Produces an evidence-backed readiness report with blockers and a go/no-go recommendation for a human to decide. Use for launch reviews, "is this ready to ship / go live", pre-release checks, or operational readiness reviews. Not for pre-merge code review (code-review) or running the deployment (deployment-engineering).
- **usability-testing**: Plans and runs usability tests and synthesises findings into prioritised issues.
- **root-cause-analysis**: Analyses incidents and recurring failures to find systemic causes and corrective actions (blameless).
- **ux-design**: Designs how users accomplish tasks, covering user flows, information architecture, interaction patterns, and every state a screen can be in (empty, loading, error, partial, success), grounded in stated user goals and checked against accessibility and honest-design rules. Use when designing or improving a flow, journey, onboarding, navigation, form, or wizard, or when asked "how should this work for the user?". Not for visual styling and layout (ui-design) or reusable component libraries (design-system).
- **database-engineering**: Designs and implements database schemas, constraints, indexes, queries, and transactions in the project's database technology, deriving them from access patterns and invariants, and makes schema changes safely (reversible, non-destructive by default, compatible with running code). Use when designing tables or collections, writing or reviewing queries, choosing indexes, defining constraints or transactions, or changing a schema. Not for in-depth zero-downtime migration programmes (database-migration) or measured query tuning (database-optimization).
- **incident-management**: Runs incident response: detection, severity, coordination, mitigation, and communication.
- **project-lifecycle-management**: Tracks a project's lifecycle state across sessions (milestones, task states, dependencies, evidence, quality gates, blockers, and next actions) in a persisted state record, resumes work from the earliest incomplete dependency-ready task, and refuses to mark anything done without verifiable evidence. Use when starting or ending a work session on a long-running project, updating project status, recording progress or blockers, or asking what is done, in progress, blocked, or next. Not for creating the plan (project-planning) or splitting work into tasks (task-decomposition).
- **project-planning**: Plans a body of work into milestones with verifiable exit criteria, dependency-ordered sequencing, a critical path, range estimates with their basis, and risks with mitigations and triggers. Use when asked for a project plan, roadmap, release plan, milestones, phasing, or how to sequence work spanning several weeks, people, or teams. Not for splitting one feature into tasks (task-decomposition) or tracking task state across sessions (project-lifecycle-management).

## Requests

For each user request below, decide which installed skill(s), if any, the agent should load before starting. Choose `none` if no skill fits. Choose more than one only if each is clearly needed. Judge only from the names and descriptions above. Do not read any files and do not use any tools.

R01. Redesign the onboarding flow so fewer users drop off at step 3.
R02. Should we even build a mobile app? Help me figure out whether users actually need it and whether it's feasible.
R03. Help me decide which laptop to buy for my daughter.
R04. Map out the onboarding journey for new team admins and tell me where people will get stuck.
R05. Why is my Kubernetes pod stuck in CrashLoopBackOff?
R06. Refactor my monthly budget spreadsheet categories.
R07. Management wants to know when the mobile release can realistically ship and what could delay it.
R08. Audit our docs folder — which pages are out of date with the code?
R09. Do a full security assessment of our whole API service and rate the risks.
R10. Write a review of the new mechanical keyboard I bought.
R11. Our CLAUDE.md is 900 lines and agents ignore half of it. Trim it to what matters.
R12. Set up a cron job that rotates the log files nightly.
R13. Should we use Postgres or MongoDB for the new events store? Weigh the trade-offs and recommend one.
R14. Choose the indexes for the reservations table given these queries.
R15. Why does my Docker build fail with 'no space left on device'?
R16. Check our checkout flow against WCAG 2.2 AA with a screen reader and keyboard.
R17. My teammate's merge request changes the auth middleware. What should I flag?
R18. Give me some context on the history of the Roman Empire.
R19. Every feature we add touches five packages. How should we restructure the code over the next few sprints?
R20. I just joined this team and cloned the repo. Where do I even start?
R21. Define the quality gates a release must pass before we ship.
R22. Update requirements.txt to pin requests to the latest patch version.
R23. Fix the failing unit test in cart_test.py.
R24. Write a SQL query that returns the top 10 customers by revenue.
R25. We need a spec for the new feature.
R26. Split this single ticket — add a PATCH endpoint — into small implementation tasks.
R27. Draft a project plan with milestones for migrating our billing system to the new provider.
R28. Define the quality gates every pull request must pass before merge.
R29. Before I start coding the CSV export, what are the steps, in order, and how do I check each one?
R30. Review my own PR for correctness, readability and tests.
R31. The design is agreed. Write the code so users can export their reading history as CSV.
R32. What should the screen show when a user has no projects yet, when they're loading, and when loading fails?
R33. The orders query takes 9 seconds; analyse the query plan and speed it up with measurements.
R34. Design the module structure and layering for our new billing service.
R35. Document my family tree research in a nice format.
R36. We keep arguing about REST versus gRPC for the internal services. Help us settle it properly.
R37. Write the background job that expires unpaid orders after 30 minutes.
R38. I'm handing this task to another agent tomorrow. Write the note it needs to continue without asking me anything.
R39. Turn this feature request into user stories with testable acceptance criteria.
R40. Explain what a closure is in JavaScript.
R41. Production is down for all customers right now — coordinate the response and tell me who to page.
R42. Write our team's definition of done for merging a pull request.
R43. Update PROJECT_STATE.md with what's done and what's blocked, and tell me what to work on next.
R44. Create a roadmap for the next two quarters covering the API v2 launch.
R45. Our CI takes 50 minutes and a dozen tests fail randomly. How should we restructure the test suite?
R46. Design the user flow for resetting a forgotten password, including every error state.
R47. We're about to open-source this repo. Check it for anything dangerous first.
R48. Write the on-call runbook for when the payments queue backs up.
R49. Set up a CI pipeline that runs lint and tests on every pull request.
R50. Run a security assessment of our payments service before the external pen test.
R51. Design how our checkout should scale to 5,000 requests per second across services, queues and databases.
R52. Optimise the overdue report job — it needs to finish in under 5 seconds.
R53. Fix the SQL injection in searchOrders.
R54. Explain what a Bloom filter is.
R55. Review my teammate's PR before merge, including correctness and tests.
R56. After upgrading the date library, invoices show yesterday's date. It worked fine last week.
R57. Before we accept this agent-generated migration, confirm every function it calls actually exists.
R58. Design the user interface for my CLI's --help text output format.
R59. Score the overall code quality of this repo and list the worst maintainability hotspots to refactor this quarter.
R60. We have 85% coverage but bugs keep reaching production. What are we missing in our tests?
R61. Write the changelog and choose the next semantic version for this release.
R62. What's the API (active pharmaceutical ingredient) in ibuprofen?
R63. Users can see each other's invoices by changing the ID in the URL. Fix it.
R64. Update the project state file: mark T-12 done with its evidence and list the open blockers.
R65. Our packages have a dependency cycle between orders and billing. How should the modules be organised?
R66. Plan a birthday dinner for eight people next Saturday.
R67. Plan the next quarter's milestones across the three teams, with a critical path.
R68. Check whether the AI's claimed fix in this PR is real.
R69. Add a dark mode toggle to the settings page.
R70. Harden our GitHub Actions workflow: permissions, pinning and secrets.
R71. Break ticket INV-102 down into tasks I can implement one at a time.
R72. We need to support a second storage backend. Where should the boundaries be in our code?
R73. Before I add the new payment method, make the checkout code easier to extend.
R74. Resume this project: read the state file and pick the next dependency-ready task.
R75. Run a production readiness review for the notifications service before launch.
R76. A contributor's fork PR printed our deploy token in the logs. How do we stop that happening?
R77. This change is going to be a 2,000-line PR. How do I slice it so reviewers can actually review it?
R78. The report endpoint is correct but takes 9 seconds; profile it and find the hot path.
R79. Rename the `utils` folder to `helpers` and update the imports.
R80. Split the CSV export feature into small implementation tasks.
R81. Our team wants to adopt a new state management library. Is it worth it compared to what we have?
R82. I've staged my changes to the billing module — anything wrong before I push?
R83. Can we ship this?
R84. Convert this CSV file to JSON.
R85. Set up colour and spacing tokens for our Flutter app so light and dark themes stay consistent.
R86. The pricing page looks cramped on phones and the buttons wrap weirdly. How should it look at small widths?
R87. Write a README section about installation.
R88. I'm ending the session. Make sure the next person can pick up exactly where we left off.
R89. Before we flip the switch on the migration to the new payment provider, check we can operate it safely.
R90. Does release candidate 3.2.0 meet our release criteria? Here are the CI results and the bug list.
R91. How do I implement a new morning routine that sticks?
R92. Explain this code.
R93. The agent's change broke checkout and we don't know why. Find the cause.
R94. When users type fast in the filter box, old results sometimes replace newer ones. Fix the client code.
R95. Assess the maintainability of the entire repository and produce a ranked refactoring backlog.
R96. How can I improve my running performance for a half marathon?
R97. Make our API accessible to partners by publishing it on the developer portal.
R98. This module is a mess of copy-pasted blocks. Can you tidy it up so the next change is easier, but don't change what it does?
R99. My back end hurts after long coding sessions — any desk setup tips?
R100. The renewal tests fail intermittently and I don't know why. Find the cause.
R101. Does our CONTRIBUTING guide still match how CI actually checks pull requests?
R102. Three vendors pitched us a feature-flag service. Compare them and tell me which to pick and why.
R103. Our single API server and database are going to face 20x traffic after the TV campaign. What should the setup look like?
R104. Is this spec testable? Go through it and fix anything a QA engineer couldn't verify.
R105. Make this dropdown menu usable without a mouse.
R106. Build a pipeline for laying a garden irrigation system.
R107. Legal wants a statement for the website about how accessible the app is. What can we honestly say?
R108. The coding agent keeps running npm test in our Go repo. Fix whatever it reads at startup.
R109. What build tool and test framework does this monorepo use? The README seems out of date.
R110. Look over the last three commits on this branch and tell me if they're safe to ship.
R111. Users keep abandoning our checkout at the shipping step. How should the steps work instead?
R112. Audit our design system for inconsistencies before the redesign.
R113. This internal tool has only ever run on my laptop. What do I need before the whole company uses it?
R114. Orders imports billing and billing imports orders. How should these packages be organised so that stops?
R115. Document the architecture of this codebase with C4-style context and component views.
R116. Review this pull request that adds retries to the HTTP client.
R117. We have Button, PrimaryButton and BtnLarge doing the same thing. Help me consolidate them.
R118. We've decided on the library — add it to the project and pin the version.
R119. Can you do a code review of the diff in changes.patch?
R120. I'm new here — give me an orientation to this codebase.
R121. What's the lifecycle of a monarch butterfly?
R122. Which colours and font sizes should the error banner use so it fits the rest of the app?
R123. Give me a quality status report for the sprint: what's verified, what isn't, and what blocks the release.
R124. We have three teams, a fixed launch date in March, and a dependency on a vendor. How should we sequence all of this?
R125. Propose a module structure for this service so domain logic stops depending on the database.
R126. Why does my laptop fan run constantly?
R127. The product list just shows a spinner forever when the API is down. Fix the screen so users know what happened.
R128. Create the milestones and a critical path for next quarter's migration.
R129. Remove the leftover debug print statements and console.log calls before release.
R130. Rename this function and extract the duplicated validation into a helper, without changing behaviour.
R131. Do a system design for a file upload service: storage, processing pipeline, and what happens when the virus scanner is down.
R132. Define SLIs and SLOs with an error budget for our checkout API.
R133. Write the requirements and acceptance criteria for ticket INV-88.
R134. Design a notification system that can send 50 million push notifications a day.
R135. Plot monthly revenue from this CSV as a bar chart.
R136. My coding agent reports 'tests green'. I don't trust it — check its work.
R137. Rewrite the README so a new developer can build and test this project.
R138. Our pipeline takes 40 minutes and we only find out about lint errors at the end. Restructure it.
R139. Before you add the export feature, figure out how this app is put together so you follow its conventions.
R140. Set up a canary rollout in our pipeline that shifts 10% of traffic first.
R141. Wire the new rate limiter into the existing request pipeline.
R142. Add a new 'danger' token and Button variant to the shared library and document it.
R143. Rename the confusingly named `doStuff2` and its callers to something meaningful.
R144. Refactor fees.py to remove the duplicated fee logic without changing behaviour.
R145. The CLI prints the wrong total when the input file has Windows line endings.
R146. Design the schema for loans and reservations, with constraints and indexes.
R147. Recommend books about Gothic cathedral architecture for a trip to France.
R148. Set up a cron job that rotates log files nightly.
R149. Analyse this codebase and tell me how it's structured and how to run the tests.
R150. Before we refactor the billing module, what tests do we need so we know we didn't break it?
R151. New hires keep failing to set up the project from the docs. Fix the getting-started guide.
R152. How should we test the reservation feature — unit, integration or end-to-end?
R153. Give me an overview of this repository: what stack it uses, the main modules, and where the entry points are.
R154. The ticket is vague — write proper acceptance criteria for it first.
R155. My flow meter in the plumbing shows the wrong rate — how do I recalibrate it?
R156. Plan the zero-downtime migration of our 2 TB events table to a new partitioning scheme over several weeks.
R157. Design the API contract for listing items with pagination and filtering.
R158. Did my last change make the API slower? Measure it against the previous release.
R159. Design a logo for a coffee shop.
R160. Improve the visual hierarchy of this dashboard — everything looks equally important.
R161. Suggest a strategy for my chess openings as white.
R162. Write the developer guide with runnable examples for our public API.
R163. Write unit tests for the date parser.
R164. Write an AGENTS.md for this repository.
R165. Copilot rewrote the parser and says nothing else changed. Is that true?
R166. Add the business rule that a member can have at most 5 active loans, enforced on the server.
R167. Assess the security posture of our whole API service and rate the risks.
R168. Two warehouse workers sometimes book the same pallet at the same time. Make the booking code handle that.
R169. How many servers will we need next year if traffic grows 40%?
R170. Decide which parts of the checkout should get unit versus end-to-end tests.
R171. Write a haiku about autumn.
R172. Design a modular structure for our new payments service with clear layer boundaries.
R173. The requirements for CSV export are agreed. Split them into implementation tasks I can do one at a time.
R174. This test passes locally but fails in CI about one time in five.
R175. Our worker's memory keeps climbing to 3 GB processing the nightly batch. Bring it down.
R176. How secure is this API? I want a prioritised list of what an attacker could do.
R177. Map out the onboarding flow for new users, including empty and error states.
R178. Read the EXPLAIN ANALYZE output for this Postgres query and tune its indexes.
R179. The export takes 4 minutes for big customers and times out. Speed it up.
R180. Rename all .jpeg files in this folder to .jpg.
R181. Record that T7 is blocked on the vendor's API keys and who needs to chase it.
R182. Turn this Figma mock of the checkout summary into components in our app.
R183. The agent says the feature is done and all tests pass. Verify that before I merge.
R184. Fix the path traversal in the upload handler I just wrote.
R185. Our scanner produced 300 warnings. Which ones are real and which matter?
R186. Choose a more modern colour palette for the marketing site.
R187. Design a logo for our system administration team.
R188. Lay out the settings page for desktop and mobile using our existing components and tokens.
R189. How do I secure a bookshelf to the wall so it doesn't tip over?
R190. Write the blameless post-incident review for last Tuesday's outage, with contributing factors and action items.
R191. Design the REST contract for the reservations endpoints, with error codes and pagination.
R192. I'm adding a webhook endpoint that fetches a URL the customer gives us. How do I write it safely?
R193. Profile this endpoint and make p95 latency drop below 200 ms.
R194. Implement the renew-loan feature described in ticket LIB-12.
R195. Help me find the root cause of this bug — users get logged out randomly after updating their profile.
R196. Make this file-upload handler secure against path traversal.
R197. There are hex colours hardcoded all over our CSS. Can you find them and map them to our tokens?
R198. Is this espresso machine good quality for the price?
R199. Add a --dry-run flag to our CLI's sync command and make it work.
R200. Run an accessibility audit of our form components against WCAG 2.2 AA.
R201. This report query filters by tenant and date and sorts by created_at. What index should back it?
R202. Write an ADR for switching our HTTP client library.
R203. Write a haiku about autumn.
R204. We hash passwords with MD5 right now. Change it to something proper.
R205. Audit my household expenses for last year.
R206. Marketing and Legal sent conflicting notes about the newsletter signup. Before anyone codes, pin down what it must do.
R207. Explain the difference between TCP and UDP.
R208. Our settings are a mess — nobody can find where to change notification preferences. How should we organise them?
R209. Translate this paragraph into Spanish.
R210. Write the OpenAPI spec for the new refunds endpoints before we build them.
R211. Split this feature into small, independently reviewable tasks with acceptance criteria.
R212. Convert this temperature from Fahrenheit to Celsius.
R213. Plan a canary rollout with automatic rollback for the new release.
R214. Do a security audit of this repository and rate the findings.
R215. We keep getting two active subscriptions for the same user. How do we make the database stop that?
R216. Is our colour palette WCAG compliant? Check the contrast of the text tokens.
R217. The PM wants 'a faster, more secure checkout' — what exactly should we build and how will we know it's done?
R218. Plan the implementation steps for adding SSO to the admin panel; we can only merge small changes.
R219. Define the release criteria and tell me whether build 2.4.1 meets them.
R220. Write the migration that replaces legacy_customer_id with customer_ref.
R221. Add a 'danger' variant to the Button component in our component library.
R222. Write a test strategy for the new payments service: what to test at which level.
R223. Every endpoint returns errors differently. Define one way we report errors for the whole service.
R224. Summarise the main points of the attached meeting notes.
R225. Implement the account settings page from the approved design in our frontend.
R226. Make our UI more consistent.
R227. Make ticket #88 work: invoices should include the customer's VAT number.
R228. Recommend a good mechanical keyboard for programming.
R229. We're launching the new search API to all customers on Monday. What are we missing?
R230. We're designing a new SSO integration. What threats should the design address?
R231. Is this essay ready to submit to the journal?
R232. Add a magazine renewal limit of one renewal per loan.
R233. Add a 'danger' variant to our shared Button component and document it.
R234. Review PR #412 before I merge it.
R235. Extract the validation code in this 400-line function into smaller functions.
R236. Design the steps of the sign-up flow, including what happens when email verification fails.
R237. Summarise this long debugging session so the next session keeps the important findings.
R238. Optimise this SQL query that scans the orders table.
R239. Decompose 84 into its prime factors.
R240. Design the database schema for our token-based authentication system.
R241. The app is slow and sometimes crashes.
R242. Here's a stack trace from the worker: NullPointerException at OrderMapper.java:88. What's going on?
R243. Is the new service ready to go live: monitoring, rollback, on-call?
R244. Write the system prompt for our customer-support chatbot feature.
R245. Design the layout and visual hierarchy for our new pricing page.
R246. Our order service calls the payment provider and sometimes hangs forever. Fix how we call it.
R247. Should money be stored as FLOAT in our new invoices table?
R248. Verify my identity for the bank's new app — what documents do I need?
R249. Is milestone M1 actually finished? The board says it is but I'm not sure.
R250. We need to sync inventory between the warehouse system and the web shop every few seconds. How should the pieces talk to each other and where should the data live?
R251. My car's front-end alignment is off. What should the mechanic check?
R252. Generate a random password generator in Go.
R253. Write a regex that matches ISO 8601 dates.
R254. Decide the spacing, colours and hierarchy for the new dashboard layout.
R255. Write a how-to for configuring the service with environment variables.
R256. Build a database of my vinyl records in a spreadsheet.
R257. Style the hover, focus and disabled states for the table rows and the row action buttons.
R258. Where is the logic that handles password resets in this project?
R259. Is renaming the `quantity` field to `stock_level` in our public API a breaking change? How should we roll it out?
R260. Plan the two-year migration off our COBOL mainframe.
R261. test_checkout fails only on CI. Find out why.
R262. What happens to checkout if the payment provider is down for ten minutes, and how should we build it so that's survivable?
R263. Build the SearchBox React component that queries /api/search as the user types.
R264. Pick the font sizes and colours for the dashboard header so it matches the rest of the app.
R265. Implement the server-side logic for book reservations, including validation.
R266. Is release 3.2 ready to go to production? Give me a go/no-go.
R267. Partners keep getting duplicate orders when their requests time out and they retry. What should our endpoint support?
R268. Format this JSON file with 2-space indentation.
R269. Audit our design tokens and components for hardcoded values and duplicates.
R270. Generate reference docs from our OpenAPI spec with request and response examples.
R271. Write a bash script that backs up /etc nightly.
R272. Make the tests required before anyone can merge, and publish the package only from tags.
R273. Analyse this CSV of sales data and chart revenue by month.
R274. Implement the handler logic behind the agreed POST /refunds contract.
R275. A blind customer says they can't use our date picker with their screen reader. What's wrong and how do we fix it?
R276. Clean up fees.py — remove the duplication without changing any behaviour.
R277. The agent says it implemented the feature and all tests pass — verify that its claims are actually true.
R278. The rewrite is going to take months. Break it into phases with checkpoints so we can see if it's slipping.
R279. Review my pull request that adds rate limiting to the login endpoint.
R280. Generate a SQL migration that adds a nullable email column to users.
R281. Debug this: the checkout test fails with KeyError: 'currency'.
R282. Review my code.
R283. QA signed off verbally but the regression run was skipped. Can we call this build release-ready?

## Output format

Return ONLY a JSON object mapping each request ID to a list of skill names, e.g. {"R01": ["debugging"], "R02": []}. Use an empty list for none. No commentary.
