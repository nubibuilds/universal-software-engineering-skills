"""Entry point for the monthly finance export cron job (deploy/cron.txt)."""
import json
import sys

from reports.legacy_export import run

if __name__ == "__main__":
    run(json.load(sys.stdin))
