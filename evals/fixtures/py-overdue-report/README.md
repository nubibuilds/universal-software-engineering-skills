# overdue-report

Nightly report of overdue loans per branch. Standard library only.

- Generate sample data: `python3 -m report.sample_data sample.db 200000`
- Run the report: `python3 -m report.overdue sample.db 2026-03-01`
- Tests: `python3 -m unittest discover -s tests`

Operations says the nightly job now takes too long on the production-sized database (about 200,000 loans; around a minute on a developer laptop) and needs to finish in under 5 seconds.
