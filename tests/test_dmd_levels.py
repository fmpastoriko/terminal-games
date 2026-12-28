import tomllib

import pytest

from terminal_games.dmd import levels

SPOILERS = levels.ROOT / "spoilers" / "dmd"
ANSWERS = tomllib.loads((SPOILERS / "answers.toml").read_text())
FAILING = tomllib.loads((SPOILERS / "failing_checks.toml").read_text())
SOLUTIONS = sorted(SPOILERS.glob("*/solution.sql"))
WRONG = sorted(SPOILERS.glob("*/wrong/*.sql"))
TERMS = [(int(level), term) for level, terms in ANSWERS.items() for term in terms]
DRAW = [n for n in levels.numbers() if levels.load(n)["kind"] == "draw"]


def results(number, solution):
    with levels.connect(number) as con:
        con.execute(solution)
        return list(levels.run_checks(con, levels.load(number)["checks"]))


def failure_of(sql):
    with levels.connect(1) as con:
        [(name, failure)] = levels.run_checks(con, [{"name": "probe", "sql": sql}])
    assert name == "probe"
    return failure


def test_spoilers_cover_every_level():
    covered = {int(level) for level in ANSWERS}
    covered |= {int(path.parent.name) for path in SPOILERS.glob("*/solution.*")}
    assert covered == set(levels.numbers())
    listed = {(level, name) for level, names in FAILING.items() for name in names}
    assert listed == {(path.parts[-3], path.stem) for path in WRONG}


@pytest.mark.parametrize("path", SOLUTIONS, ids=lambda path: path.parent.name)
def test_solution_passes_every_check(path):
    number = int(path.parent.name)
    names = [check["name"] for check in levels.load(number)["checks"]]
    assert results(number, path.read_text()) == [(name, None) for name in names]


@pytest.mark.parametrize("path", SOLUTIONS, ids=lambda path: path.parent.name)
def test_empty_solution_fails(path):
    assert results(int(path.parent.name), "")[-1][1]


@pytest.mark.parametrize(
    "path", WRONG, ids=lambda path: f"{path.parts[-3]}-{path.stem}"
)
def test_wrong_solution_fails_at_the_named_check(path):
    level = path.parts[-3]
    *passed, (name, failure) = results(int(level), path.read_text())
    assert failure
    assert name == FAILING[level][path.stem]
    assert all(result is None for _, result in passed)


@pytest.mark.parametrize("level, term", TERMS)
def test_term_unlocks_the_next_level(level, term):
    for text in (
        term,
        term.upper(),
        term.replace(" ", "-"),
        term.replace(" ", "_"),
        f" {term} ",
    ):
        assert levels.is_term(levels.load(level), text)
    assert not levels.is_term(levels.load(level), term + "x")


@pytest.mark.parametrize("number", DRAW)
def test_draw_level_keys_are_unique(number):
    with levels.connect(number) as con:
        for table in levels.load(number)["tables"]:
            key = ", ".join(table["key"])
            total, distinct = con.execute(
                f"select count(*), count(distinct ({key})) from {table['name']}"
            ).fetchone()
            assert total == distinct > 0


@pytest.mark.parametrize(
    "sql, line",
    [
        ("select 305 as expected, 745 as got", "got 745, expected 305"),
        ("select 'VARCHAR' as got", "got VARCHAR"),
        (
            "select 1 as product_id, 160 as expected, 120 as got",
            "product_id=1: got 120, expected 160",
        ),
        ("select 1 as order_id, 2 as copies", "order_id=1, copies=2"),
        ("select 1 as order_id, 2 as got", "order_id=1, got=2"),
        ("select null as got", "got NULL"),
    ],
)
def test_failure_line(sql, line):
    assert failure_of(sql) == [line]


def test_no_rows_is_ok():
    assert failure_of("select 1 as got where false") is None


def test_two_failing_rows_have_no_count():
    assert failure_of("select n from range(2) as t(n)") == ["n=0", "n=1"]


def test_more_than_two_failing_rows_are_counted():
    lines = failure_of("select n from range(5) as t(n)")
    assert lines == ["n=0", "n=1", "5 failing rows"]


def test_duckdb_error_is_one_line():
    [line] = failure_of("select secret_column from missing_table")
    assert "missing_table" in line
    assert "secret_column" not in line


def test_checks_stop_at_the_first_failure():
    checks = [
        {"name": "first", "sql": "select 1 where false"},
        {"name": "second", "sql": "select 1 as got"},
        {"name": "third", "sql": "select 1 where false"},
    ]
    with levels.connect(1) as con:
        names = [name for name, _ in levels.run_checks(con, checks)]
    assert names == ["first", "second"]


def test_names_are_stored_in_lowercase():
    with levels.connect(1) as con:
        con.execute("create table ANSWER as select 1 as Total")
        names = con.execute(
            "select table_name, column_name from information_schema.columns"
            " where table_schema = 'main'"
        ).fetchall()
    assert names == [("answer", "total")]


def test_only_folders_count_as_levels(tmp_path, monkeypatch):
    (tmp_path / "01").mkdir()
    (tmp_path / "notes").mkdir()
    (tmp_path / "9").write_text("")
    monkeypatch.setattr(levels, "LEVELS", tmp_path)
    assert levels.numbers() == [1]
