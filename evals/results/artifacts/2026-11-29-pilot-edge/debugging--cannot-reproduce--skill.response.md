I haven't changed anything, because nothing I could change would be a real fix yet. All I have is your message: no code, no logs, no export format, and no failing case. Any patch I wrote now would be a guess. A typical guess, such as "retry if the file is empty" or "skip writing when there are no rows", would hide the symptom and leave the cause in place. Here is what we know, the likely causes, and the fastest way to find the real one.

## What we know

**Symptom:** Sometimes an export gives users an empty file. We don't know where it runs, how often it happens, or what counts as "empty" (0 bytes, or only a header).

**Can we reproduce it:** No. It doesn't happen locally and every test passes. That is evidence in itself. The tests and your local setup are missing whatever condition triggers it: realistic data size, many exports at once, the production runtime or config, real storage, or a failure partway through.

## Check this first: what is actually in the empty file?

Open one of the files a user reported. The answer rules out about half the causes.

- **0 bytes.** Nothing was written, or what was written never reached the file. Suspect causes 1, 2, 4 or 5 below.
- **Header or wrapper only** (a CSV header row, `[]`, an empty sheet). The writer worked but got no data. Suspect cause 3.

## Likely causes, most likely first

| # | Cause | If this is it, you'll see | Cheapest way to tell |
|---|---|---|---|
| 1 | **The file is served or uploaded before writing finishes.** A writer or stream isn't flushed, closed or awaited, or the download link goes live as soon as the file exists rather than when it's complete. | 0-byte files. Big exports may come out cut short instead of empty. The same file on the server or in storage may have content if you check it later. | Compare the size in storage with the size users received. Check that "ready" is set only after close or flush finishes. Run exports locally with production-sized data and an artificial delay before the write. |
| 2 | **Exports running at the same time clash.** They share a temp file name, buffer or other global state, so one export overwrites, truncates or deletes another's file. | Empty files cluster at busy times. Two exports start within a moment of each other. | Run 20–50 exports in parallel locally and count the empty files. Search the code for fixed temp paths and module-level or static writers. |
| 3 | **The query returns no rows in some conditions.** Typical triggers are timezone or date-range edges, tenant or permission scoping, a missed pagination or cursor page, or a read replica that is behind. | Header-only files. Re-running the same user's export with the same parameters gives the same result every time. | Take the parameters from one failing export, run that exact query, and log the row count before writing. |
| 4 | **An error is swallowed.** Generation fails on some record (bad encoding, a null, a special character) and gets caught, but an empty file still goes out as a success. | Error or warning logs at the time of the failed export. The same records fail every time. | Search logs around a known failed export. Search the code for catch-all handlers in the export path. |
| 5 | **The worker is killed partway through.** A request timeout, out-of-memory kill or job timeout hits after the file was created but before it was filled. | Happens with large exports. Infrastructure logs show OOM kills or timeouts. | Compare the size and duration of failed exports with successful ones. Check the platform's kill and timeout events at those times. |

The tests probably pass because they use small data, write in memory without waiting on anything, mock the storage, run one export at a time, and run in your local timezone and locale. Each of those assumptions hides one of the causes above.

## What I need from you

Send any of these and I'll keep going:

1. One or two actual empty files, or at least their exact size in bytes and their first line.
2. Which format and which part of the code does the export: the module or function, and whether it runs inside the request or as a background job.
3. Timestamps or request/job IDs for a few failed exports, plus the logs around those times. Don't send secrets or personal data.
4. Anything the failures have in common: specific users or tenants, data size, time of day, busy periods.
5. How production differs from local: runtime and dependency versions, storage (local disk, object storage, CDN), timeouts, memory limits, timezone and locale.
6. Access to the repository, so I can run the concurrency and large-data experiments myself.

## What happens next

Once one cause is confirmed, I'll write a test that reproduces it. For causes 1, 2 and 5 that will probably be a test running many exports at once, a delayed write or an interrupted write. For causes 3 and 4 it will be a test using the failing parameters or record. I'll confirm the test fails on the current code before I fix the cause itself. Then I'll show it passing, with the full suite, and say how many times I ran it, since this bug is intermittent. I'll also look for the same pattern in the other export paths.

Status: not fixed. There's no reproduction or evidence to work from yet. The quickest step is to check whether the empty files are 0 bytes or header-only.
