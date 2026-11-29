# report-download

Serves generated CSV reports from the reports directory (`REPORTS_DIR`, default `/srv/reports`) to
signed-in finance users. The nightly job writes reports there; the service only reads them.

`GET /reports/<name>` returns the file. Authentication happens upstream in the gateway.

## Conventions

- A bad report name throws `InvalidReportNameError` from `src/errors.ts`; the handler maps it to 400.
  A missing file maps to 404. Never leak file-system paths in responses.
- No runtime or development dependencies; Node's standard library only. TypeScript runs on Node's
  type stripping, so avoid enums, namespaces and parameter properties.
- Every behaviour change comes with tests in `test/`.

## Commands

    npm test        # runs node --test (Node 22.18 or later)
