I can help, but I need to know more before I design anything. I can't see the app, its screens, its analytics, or any research, so a redesign now would be guesswork: a list of general best practices that may not touch your real problem. Three questions to start:

1. **Which flow or screen?** For example sign-up, onboarding, checkout, search, settings, cancellation, or a particular form. If you're not sure, which part of the app gets the most complaints?
2. **Who uses it, and what are they trying to do?** In their own words, e.g. "a returning customer wants to reorder last month's items quickly." Are they first-time users or regulars? Experts or the general public?
3. **What's going wrong, and how do you know?** For example people drop off at step 3, support gets tickets about X, users can't find Y, or a stakeholder thinks it "feels clunky." Any evidence helps: numbers, tickets, session recordings, or quotes.

These would also help, if you have them:

- **What the business needs from this flow**, such as more sign-ups, fewer support tickets, or higher conversion, and how you'd measure success.
- **Constraints**: platform (web, iOS, Android), legal or security requirements (consent, payments, identity checks), and technical limits.
- **What exists today**: screenshots, a short description of each step, or the code or repo.

**If you don't have answers yet,** pick the one flow that matters most to your users or your business and describe its current steps, even roughly ("user taps Sign up, enters email and password, gets a verification email..."). I'll start from that. I'll label my assumptions and won't invent personas or research findings.

**What you'll get once I know the flow and the problem:**

- A one-line task statement with a success measure ("<user> wants to <goal> so that <outcome>").
- The current flow mapped out, with the confusion and drop-off points and the evidence for each.
- A redesigned flow, step by step from entry point to landing, with steps removed where they don't serve the user.
- Every state for every screen: empty or first use, loading, partial data, errors (validation, system, network), success, and permission denied or offline where they apply. Each error state will say how to recover and will keep what the user typed.
- Edge cases: back and cancel, interruptions and resuming, double submission, expired sessions or links, and undo or confirmation for destructive actions.
- Where the flow sits in the navigation, with labels in your users' own words.
- Flow-level accessibility checks (keyboard order, focus movement, announced errors, nothing that depends on colour or timing alone) and an honesty check for deceptive patterns.
- A lightweight way to test it, such as one metric to watch plus about 5 users attempting the task.

Which flow should we start with?
