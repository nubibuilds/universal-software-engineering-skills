# Debugging Techniques

Read the section that matches the situation named in the workflow or the decision table.

## Contents
1. Bisecting history
2. Delta debugging (shrinking inputs)
3. Flaky failures
4. Environment differences
5. Instrumentation without side effects

## 1. Bisecting history

Use this when a known-good version and a known-bad version both exist.

1. Confirm both endpoints: the reproduction passes on the good version and fails on the bad one.
2. With git:
   ```
   git bisect start <bad> <good>
   git bisect run <command that exits 0 on good, non-zero on bad>
   git bisect reset
   ```
   The script must return exit code 125 for commits that cannot be tested, such as build failures, so that git skips them instead of mis-classifying them.
3. Without version control, or for dependency regressions, bisect the *versions* of the suspect dependency, or bisect the configuration differences between the two states.
4. The first bad commit tells you *where* to look, not *why*. Continue with workflow step 4.

`git bisect` checks out other commits. Make sure the working tree is clean, or stash with the user's agreement, before starting, and run `git bisect reset` afterwards.

## 2. Delta debugging (shrinking inputs)

Use this when a large input triggers the failure.

1. Split the input in half, and keep whichever half still fails.
2. If neither half fails alone, the failure needs parts of both. Split into quarters and try removing one piece at a time.
3. Repeat until removing any single piece makes the failure disappear. The remainder is the minimal failing input.
4. Turn the minimal input into the regression test.

## 3. Flaky failures

Check these suspects in this order:

| Suspect | Test |
|---|---|
| Test order or shared state | Run the failing test alone, then the suite in reverse or random order. Look for global, static, singleton, database, or file state that tests do not reset. |
| Time | Hard-coded dates, timezones, daylight-saving boundaries, timeouts that are too tight, and `now()` called twice. Freeze or inject the clock. |
| Randomness | Unseeded random generators and dependence on iteration order of hashes or maps. Seed them, and log the seed on failure. |
| Concurrency | Unawaited async work, missing synchronisation, check-then-act races. Add stress: more iterations, parallelism, artificial delays at suspected interleavings. |
| External dependencies | Network, a shared test database, filesystem paths, ports. Isolate or fake the dependency and see whether the flake disappears. |
| Resources | Leaked connections, file handles, or memory across tests. Watch the counts across iterations. |

Never "fix" a flaky test by adding sleeps, raising timeouts without cause, or adding automatic retries. These hide real races, which then surface in production.

## 4. Environment differences

Compare the working and failing environments:

- Runtime, compiler, and dependency versions. Compare lockfiles, and check whether a lockfile was ignored.
- Configuration and environment variables. Compare variable *names* and non-secret values only.
- OS, architecture, filesystem case sensitivity, path separators, and line endings.
- Locale, encoding, timezone, and default character set.
- Data: schema version, presence or absence of records, size.
- Resources: memory or CPU limits, file-descriptor limits, network policy.
- Build flags and feature flags.

Change one difference at a time, moving the failing environment towards the working one, until the failure disappears.

## 5. Instrumentation without side effects

- Log the *shape* of data (types, lengths, keys, IDs) rather than full payloads, and never log credentials or personal data.
- Prefer a debugger or a temporary assertion over permanent log statements.
- Mark every temporary change, for example with a `DEBUG-TEMP` comment, so it is easy to find and remove at workflow step 9.
- When adding observability on purpose, treat it as a real change. Follow the project's logging conventions and get it reviewed.
