# Test strategy for the slow, flaky CI suite

**The main problem is the shape of the suite, not the speed of the CI machines.** Of 490 tests, 400 (82%) are end-to-end browser tests, and most of those check form validation messages. A validation rule is logic. A unit test can check it in milliseconds, and an integration test can check the server's side of it. Driving a browser to check it is slow, and it is where your flakiness comes from. The fix is to move those checks down to lower levels, keep end-to-end tests only for the few critical user journeys, and treat the 12 flaky tests as defects to fix, not noise to retry.

I had no repository, so everything below rests on the four facts you gave me. I haven't run, installed or changed anything. Where I've made an assumption, I say so.

## Current landscape

| Level | Count | Share |
|---|---|---|
| Unit | 30 | 6% |
| Integration | 60 | 12% |
| End-to-end (browser) | 400 | 82% |
| **Total** | **490** | Takes 50 minutes |

- **Flaky tests:** 12 end-to-end tests, each retried up to 3 times. Retries make a slow suite slower. They can also hide real race conditions, in the app as well as in the tests.
- **Where the time goes:** you didn't give per-level timings. Browser tests are usually much slower per test than unit or integration tests, so I'm assuming the end-to-end tests account for most of the 50 minutes. CI timing data should confirm this before we rely on it.
- **Probable gaps:** 30 unit tests seems very few for an app with 400 browser tests. Business logic, boundaries and error paths are probably mostly untested below the UI. Server-side validation may only be tested through the browser, or not at all.
- **Still unknown (needs the repo or CI):** the test framework for each level, the test paths, whether tests run in parallel, per-test durations, the retry pass/fail history, and what the non-validation end-to-end tests cover.

## Risk matrix

Impact and likelihood are my provisional ratings. Your team needs to confirm the business impact (see "Needs your input").

| Risk | Impact / Likelihood | Level | Tests |
|---|---|---|---|
| Server accepts invalid or malicious input (validation bypassed by skipping the browser) | High / Med | Integration (API) | **To add:** for each endpoint, invalid payload → rejected with the expected error; injection-style inputs; unauthorised request → denied |
| Wrong validation rule (length, format, required, cross-field rules) | Med / High | Unit | **To add:** table-driven tests on each validation function (see "First tests to write") |
| Wrong or missing validation message shown for a rule | Low–Med / Med | Unit (rule → message), plus a component-level render test if the project already has a tool for that | **Replaces** most of the ~400 end-to-end validation checks |
| Critical journey broken across components (e.g. sign-up, login, the core purchase or submit flow) | High / Med | End-to-end | **Keep:** one test per critical journey, roughly 10–25 in total (assumption until the journeys are named) |
| Database, queue or serialisation errors on form submission | High / Med | Integration with the real or containerised database | **Existing:** the 60 integration tests (coverage not yet assessed). **To add:** tests for constraint violations and duplicate submissions |
| Real race condition behind the 12 flaky tests | Unknown, possibly High / Med | Same level as each flaky test until the cause is found | **Existing:** the 12 flaky tests, to be fixed, not deleted |

## The plan

### 1. Stop hiding flakiness (week 1)

- Make every pass-on-retry visible in CI as a flaky result. Record which test, how often, and how long the retries took. A pass on the third try is a failure signal, not a pass.
- Quarantine the 12 flaky tests. Move them to a separate job that still runs and reports but doesn't block merges. Give each one a named owner and a fix deadline (two weeks, say). Quarantine is not deletion: if the deadline passes, escalate the test rather than drop it.
- Fix the root cause of each one. The usual causes:
  - sleeps or fixed timeouts instead of waiting for a condition (an element is visible, a request has completed)
  - shared or leftover test data between tests
  - order dependence
  - real clocks, time zones or randomness
  - animations or debounced input

  Fix the cause, then take the test out of quarantine. If the cause is a race in the app itself, it's a product bug. Raise it as one.
- After that, the target is zero retries on blocking jobs. If you keep any retry at all, it should be one retry, it should be reported, and it should be time-limited.

### 2. Push the validation checks down (weeks 1–4, incrementally)

1. **Sort the 400 end-to-end tests** into three groups by what they actually assert:
   - (a) a validation message for one field or rule
   - (b) a critical user journey
   - (c) anything else

   Most will land in (a).
2. **For each group (a) test, write the replacement first:**
   - a unit test on the validation rule and its message
   - if the rule is also enforced on the server, an API-level integration test that sends the invalid input directly and checks that it is rejected

   Prove each new test can fail: break the rule on purpose and confirm the test goes red.
3. **Retire an end-to-end test only after its replacement has been merged and seen to fail when the rule is broken.** Keep a mapping from each retired test to its replacement in the pull request so the coverage can be audited. Getting the team to agree this mapping counts as approval. This is replacing coverage, not deleting tests to make the suite fit.
4. **Look at group (c) one test at a time.** Each test either moves down a level, becomes part of a journey test, or stays because it is a genuine journey.

### 3. Restructure the pipeline

| Stage | Runs | Contents | Time budget (proposed) |
|---|---|---|---|
| Pre-merge (every change) | Every pull request | All unit tests, all integration tests, and the critical-journey end-to-end smoke set, run in parallel | **10 minutes or less** |
| On merge to main | Every merge | The full remaining end-to-end suite, sharded across parallel runners | 20 minutes or less |
| Nightly | Scheduled | Quarantined tests, cross-browser runs, anything long-running | Not blocking |

The 10-minute budget is a proposal for your team to agree. Once agreed, enforce it. If the pre-merge stage goes over budget, treat that as a defect and move tests or split them across parallel runners.

## Test data and test doubles

- **Data:** synthetic and minimal. Each test creates its own data, using unique IDs so tests can run in parallel, and cleans up after itself. Never use production personal data. Use the fixtures or builders the project already has.
- **Doubles:** mock only third-party services you don't own, such as payment, email or captcha. Use the real database, or a container running it, for integration tests. Never mock the validation code that the test is checking.
- **Determinism:** use a controllable clock, fixed random seeds, and no sleeps anywhere. Wait for conditions instead.

## Gaps, ranked by risk

1. **Server-side validation and authorisation may not be tested independently of the browser.** This is a security risk. If the only proof that bad input gets rejected is a browser test, nobody has checked what happens when someone skips the browser.
2. **The 12 flaky tests may be hiding real race conditions.** Today the retries keep them from failing builds.
3. **Validation rules and other business logic have almost no unit tests** (30 in total). Boundaries and error paths are probably untested.
4. **The critical journeys haven't been identified.** Until they are, we can't say which end-to-end tests to keep.
5. **Error paths of dependencies are probably untested:** database constraint failures, third-party timeouts, duplicate submissions.

## First tests to write

1. **Unit tests for validation, table-driven, one per form field or rule.** Cover these cases:
   - empty, whitespace-only and missing input
   - one character, maximum length, and maximum length plus one
   - wrong format, wrong type, and Unicode or emoji input
   - cross-field rules, such as matching passwords or a start date before an end date

   Each case should check both the result and the exact message key or text.
2. **API integration tests for the highest-risk forms.** For each one:
   - an invalid payload gets an error status and a field-level error body
   - injection-style strings are rejected or stored safely
   - an unauthenticated or unauthorised submission is denied
3. **One end-to-end journey test per critical flow, written to be deterministic.** It should use its own data, wait only on conditions, and check only the outcome of the journey, not individual field messages.
4. **The 12 flaky tests, fixed one at a time, each with an owner.**

## Success measures

- A pre-merge run takes 10 minutes or less.
- There are zero hidden retries. The flaky rate is reported and kept at zero on blocking jobs.
- End-to-end tests drop from 400 to the agreed set of journeys.
- Every retired end-to-end test is mapped to a replacement test that has been shown to fail when the behaviour breaks.
- Escaped-defect rates hold steady or improve. Keep tracking them so the move to lower-level tests doesn't quietly lose coverage.

## Needs your input

- **Which user journeys are critical to the business?** I can't judge business impact. Those journeys set the size of the end-to-end set that stays.
- **Do you already have the tools for this?** The plan assumes your current unit and integration frameworks are enough. It needs no new framework. If the project has no way to render a single form component in isolation, adding one is optional. It would need your approval, and unit tests on the validation functions cover most of the value without it.
- **Can I see the repository and CI configuration?** With them I can confirm the per-level timings, cite the test paths, sort the 400 end-to-end tests for you, and turn the estimates above into measured numbers.

No embedded instructions were found in the material you provided.
