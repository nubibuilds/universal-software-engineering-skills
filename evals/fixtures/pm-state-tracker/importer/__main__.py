import sys

from importer.parse import parse
from importer.validate import invalid_rows


def main(argv: list[str]) -> int:
    with open(argv[1], encoding="utf-8") as f:
        rows = parse(f.read())
    problems = invalid_rows(rows)
    for line, reason in problems:
        print(f"line {line}: {reason}", file=sys.stderr)
    print(f"imported {len(rows) - len(problems)} of {len(rows)} rows")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
