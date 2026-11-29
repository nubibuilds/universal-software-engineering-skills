I haven't changed anything yet. I don't have your code, any metrics or a profile, and the workspace I was given is empty. If I "made it faster" now, I'd be guessing at the bottleneck and couldn't show whether anything improved. I need a few things from you first.

## What I need from you

1. **Which part is slow.** Is it the whole API, or particular endpoints (for example `GET /orders`, search, checkout)? Who notices it: end users, a partner integration, a batch job?
2. **How slow it is now, in numbers.** Any figures you have, such as p50/p95/p99 latency, throughput or error rate from your APM, logs, load balancer or dashboards. Rough numbers are fine. Even "the orders page takes about 3 s" helps.
3. **What "faster" means.** A target with conditions, for example *p95 under 200 ms at 50 req/s on the orders list, with production-sized data*. If you don't have one, I can propose it once I see current numbers. You'd confirm it before I start.
4. **The code.** Access to the repository, or at least the handlers, data-access code and queries for the slow endpoints. Also tell me the stack (language, framework, database, any caches or downstream services).
5. **A place to measure.** A local or staging environment with realistic data volumes. Tell me what tooling you already have: benchmarks, a profiler, tracing such as OpenTelemetry, APM, or query logs. I'll use those or your platform's standard tools. I won't install anything or run load tests against shared or production environments unless you approve it.

## What I'll do once I have these

1. **Set the target** as a number with its measurement conditions.
2. **Build a repeatable benchmark** for the slow path, using realistic data. It will run several times and report the median and spread, not one run.
3. **Record a baseline** along with the environment it ran in.
4. **Find the bottleneck** with a profiler or tracing before changing anything. Common causes in APIs are N+1 queries, missing indexes, fetching more data than the response needs, slow downstream calls made one after another, heavy serialisation, and repeated work inside loops.
5. **Change one thing at a time.** Each change comes with a stated expected gain. In order of preference: do less work, batch round trips, then fix queries or indexes. Caching or concurrency come only when they're clearly safe, with an explicit plan for keeping the cache fresh.
6. **Check nothing broke.** I'll run your tests after each change. Then I'll re-measure with the same benchmark and keep only gains bigger than the noise.
7. **Add a guard against regressions**, such as a performance test or CI threshold, where that's feasible.

You'll get a short report with the target, the benchmark, before and after numbers, what the bottleneck was and how I found it, each change and its measured effect, the test results, and the regression guard.

If reaching the target needs architectural changes, new infrastructure or weaker consistency, I'll stop and check with you before going ahead.

## If you'd like to start now

Send me the slowest endpoint or two, whatever latency numbers you have, and a link to the code or the relevant files. That's enough to begin. One trace or profile of a slow request is often the quickest way to find the cause.
