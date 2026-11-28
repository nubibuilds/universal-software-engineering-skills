# Code Review Checklist

Read this during workflow step 3. Ask only the questions that apply to the change. Every "no" or "unsure" answer is a candidate finding that must be verified (step 4) before you report it.

## Contents
1. Correctness
2. Security
3. Tests
4. Design and maintainability
5. Operability
6. Data and compatibility
7. Dependency and build changes

## 1. Correctness
- Does the change do what the stated intent says, completely? Look for missing cases in branches and `switch` or `match` statements.
- Boundaries: empty collections, zero, negative, maximum sizes, off-by-one in ranges and pagination.
- Absent values: null, undefined, None, or missing keys, both in input and in data that is already stored.
- Error paths: is every failure either handled or propagated deliberately? Are any errors swallowed?
- Partial failure: if step 2 of 3 fails, is state left consistent? Is the operation safe to retry (idempotent)?
- Resources: are files, connections, locks, and subscriptions released on every path?
- Concurrency: shared mutable state, check-then-act, missing `await`, missing synchronisation, assumptions about ordering.
- Time and locale: timezones, daylight-saving time, clocks, number and date formats.
- Callers: does every existing call site still work with the new signature or behaviour?

## 2. Security
- Untrusted input reaching SQL or NoSQL queries, shell commands, file paths, HTML or templates, regular expressions, deserialisation, or URLs fetched by the server (SSRF).
- Is authorisation checked on each new entry point, at the object level, not just "logged in"?
- Secrets: anything hard-coded, logged, returned in errors, or committed in configuration.
- Cryptography: home-made constructions, weak algorithms, a non-cryptographic random source used for tokens.
- Unsafe defaults: permissive CORS, debug mode, disabled TLS verification, world-readable files.
- New dependencies: whether they are maintained, have a compatible licence, and come from a trustworthy source.

## 3. Tests
- Is there a test for each new behaviour and each fixed bug?
- Would the tests fail if the change were reverted? If they would pass either way, they do not test the change.
- Do assertions check outcomes, not just that no exception was raised?
- Are mocks hiding the behaviour under test?
- Were any tests deleted, skipped, or weakened? Each removal needs a reason.
- Is the test deterministic, or does it depend on time, order, randomness, or the network?

## 4. Design and maintainability
- Does the change follow the existing architecture, layering, and dependency direction?
- Does it duplicate a utility or pattern that already exists in the codebase?
- Is the complexity proportional to the problem? Watch for speculative generality and needless indirection.
- Do names describe intent? Do public interfaces stay minimal?
- Is dead code, commented-out code, or a leftover debug statement left behind?

## 5. Operability
- Will failures be diagnosable? Do log messages and errors carry context but no secrets?
- Is new configuration documented, validated, and given safe defaults?
- Does performance hold on realistic data sizes? Look for N+1 queries, unbounded loops or loads, and missing pagination.
- Can the change be rolled back? Do deploy order and feature flags matter?

## 6. Data and compatibility
- Schema or migration changes: are they backward compatible with the running version during deployment? Are they reversible? Are they safe on large tables?
- API, schema, or message contract changes: are they additive, or do they break consumers? Is the version bumped if they break?
- Serialised or stored formats: can the old data still be read?

## 7. Dependency and build changes
- Are lockfiles updated consistently with the manifests?
- Is the version range appropriate, without unnecessary floating ranges?
- Are CI changes still least-privilege, with no new secrets exposed to untrusted pull requests?
