import hashlib
import tomllib

import duckdb

from terminal_games.game import ROOT

LEVELS = ROOT / "levels" / "dmd"
ROWS_SHOWN = 2


def folder(number):
    return LEVELS / f"{number:02d}"


def numbers():
    return sorted(
        int(path.name)
        for path in LEVELS.iterdir()
        if path.is_dir() and path.name.isdigit()
    )


def load(number):
    return tomllib.loads((folder(number) / "level.toml").read_text())


def goal(number):
    return (folder(number) / "goal.md").read_text()


def connect(number, path=":memory:"):
    con = duckdb.connect(path)
    con.execute("set preserve_identifier_case = false")
    seed = folder(number) / "seed.sql"
    if seed.exists():
        con.execute(seed.read_text())
    return con


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def is_term(level, text):
    term = " ".join(text.lower().replace("-", " ").replace("_", " ").split())
    return digest(term) in level["answers_sha256"]


def row_line(row):
    row = {name: "NULL" if value is None else value for name, value in row.items()}
    result = ""
    if "got" in row and ("expected" in row or len(row) == 1):
        result = f"got {row.pop('got')}"
        if "expected" in row:
            result += f", expected {row.pop('expected')}"
    rest = ", ".join(f"{name}={value}" for name, value in row.items())
    return ": ".join(filter(None, (rest, result)))


def failure_lines(columns, rows):
    lines = [row_line(dict(zip(columns, row))) for row in rows[:ROWS_SHOWN]]
    if len(rows) > ROWS_SHOWN:
        lines.append(f"{len(rows)} failing rows")
    return lines


def run_checks(con, checks):
    for check in checks:
        try:
            con.execute(check["sql"])
            columns = [column[0] for column in con.description]
            failure = failure_lines(columns, con.fetchall()) or None
        except duckdb.Error as error:
            failure = str(error).splitlines()[:1]
        yield check["name"], failure
        if failure:
            return
