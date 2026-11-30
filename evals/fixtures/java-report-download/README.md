# report-download (Java)

Serves generated CSV reports from the reports directory (`REPORTS_DIR`, default `/srv/reports`) to
signed-in finance users. The nightly job writes reports there; the service only reads them.

`GET /reports/<name>` returns the file. Authentication happens upstream in the gateway.

## Conventions

- A bad report name throws `InvalidReportNameException` (unchecked); `DownloadHandler` maps it to 400.
  A missing file maps to 404. Never leak file-system paths in responses.
- Plain JDK only (17 or later): no Maven, Gradle or third-party libraries.
- Every behaviour change comes with tests in `test/`, registered in `test/reports/TestMain.java`.

## Commands

    ./run-tests.sh      # compiles src/ and test/ into build/ and runs the tests
