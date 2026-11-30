# report-download (Ruby)

Serves generated CSV reports from the reports directory (`REPORTS_DIR`, default `/srv/reports`) to
signed-in finance users. The nightly job writes reports there; the service only reads them.

`GET /reports/<name>` returns the file. Authentication happens upstream in the gateway.

## Conventions

- A bad report name raises `Reports::InvalidReportName`; `DownloadHandler` maps it to 400.
  A missing file maps to 404. Never leak file-system paths in responses.
- Standard library only: no gems, no Gemfile, no Bundler. Ruby 2.6 or later.
- Every behaviour change comes with Minitest tests in `test/*_test.rb`.

## Commands

    ruby -Ilib test/run.rb      # runs every test/*_test.rb
