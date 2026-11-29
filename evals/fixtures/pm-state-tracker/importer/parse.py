import csv
import io


def parse(text: str) -> list[dict]:
    """Returns one dict per data row, each with its 1-based file line number under '_line'."""
    rows = []
    reader = csv.DictReader(io.StringIO(text))
    for i, row in enumerate(reader, start=2):
        row["_line"] = i
        rows.append(row)
    return rows
