def invalid_rows(rows: list[dict]) -> list[tuple[int, str]]:
    """Returns (line number, reason) for every row missing an email or with a non-numeric age."""
    problems = []
    for row in rows:
        if not row.get("email"):
            problems.append((row["_line"] - 1, "missing email"))
        elif row.get("age") and not row["age"].isdigit():
            problems.append((row["_line"] - 1, "age is not a number"))
    return problems
