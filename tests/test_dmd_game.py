import fcntl
import os
import re
import signal
import sys
import time
import tomllib
from contextlib import suppress
from datetime import date

import duckdb
import pytest
from conftest import Terminal

from terminal_games.dmd import levels
from terminal_games.dmd.main import DataModelling, main

SPOILERS = levels.ROOT / "spoilers" / "dmd"
ANSWERS = tomllib.loads((SPOILERS / "answers.toml").read_text())
TODAY = date(2026, 12, 28)
KINDS = {number: levels.load(number)["kind"] for number in levels.numbers()}
BUILD = next(number for number, kind in KINDS.items() if kind == "build")
DRAW = next(number for number, kind in KINDS.items() if kind == "draw")

FAKE_CHECKS = {
    "a table": "select 1 where (select count(*) from answer) = 0",
    "the right total": "select n, 3 as expected, n as got from answer where n <> 3",
    "the longest check name": "select 1 where false",
}


@pytest.fixture
def save(tmp_path):
    return tmp_path / "save"


@pytest.fixture
def game(save):
    return DataModelling(save, lambda: TODAY)


@pytest.fixture
def fake_level(tmp_path, monkeypatch):
    folder = tmp_path / "levels" / "01"
    folder.mkdir(parents=True)
    checks = "".join(
        f'[[checks]]\nname = "{name}"\nsql = "{sql}"\n'
        for name, sql in FAKE_CHECKS.items()
    )
    (folder / "level.toml").write_text(f'kind = "build"\ntitle = "Sum"\n{checks}')
    (folder / "goal.md").write_text("Goal\n  Make answer.\n")
    (folder / "seed.sql").write_text("create table numbers as select 3 as n")
    monkeypatch.setattr(levels, "LEVELS", folder.parent)


@pytest.fixture
def fake_game(fake_level, save):
    return DataModelling(save, lambda: TODAY)


def test_first_run_starts_level_1(game):
    assert (
        game.show()
        == f"Level 1: {levels.load(1)['title']}\n\n{levels.goal(1).rstrip()}"
    )
    assert game.type("goal") == game.show()


@pytest.mark.parametrize(
    "line, message",
    [
        ("check", "This level has no check. Type answer and the term."),
        ("select 1;", "This level has no data."),
    ],
)
def test_error_message(game, save, line, message):
    assert game.type(line) == message
    assert game.playing["solved"] is False
    assert not (save / "01").exists()


def test_full_play(game):
    for number in levels.numbers():
        if KINDS[number] == "name":
            term = ANSWERS[f"{number:02d}"][0]
            reply = game.type(f"answer {term}")
            assert reply == f"Right.\nLevel {number} is done. Type next."
        else:
            [solution] = (SPOILERS / f"{number:02d}").glob("solution.*")
            game.answer_path(number).write_text(solution.read_text())
            assert game.type("check").endswith(
                f"\n\nLevel {number} is done. Type next."
            )
        message = game.type("next")
    assert (
        message
        == f"All {len(levels.numbers())} levels are done. Next review: 2026-12-29."
    )


def test_next_moves_on_when_the_answer_is_right_but_not_checked(game):
    game.start(BUILD, "practice")
    [solution] = (SPOILERS / f"{BUILD:02d}").glob("solution.*")
    game.answer_path(BUILD).write_text(solution.read_text())
    assert game.type("next").startswith("Level 1: ")
    assert game.playing["level"] == 1


@pytest.mark.parametrize(
    "number, name, starter",
    [(BUILD, "solution.sql", ""), (DRAW, "erd.mmd", "erDiagram\n")],
)
def test_start_creates_files_once(save, number, name, starter):
    game = DataModelling(save, lambda: TODAY)
    game.start(number, "practice")
    answer = save / f"{number:02d}" / name
    assert answer.read_text() == starter
    assert answer.with_name("level.duckdb").exists()
    assert game.show().endswith(f"\n\nYour file: {answer}")
    answer.write_text("my work")
    reopened = DataModelling(save, lambda: TODAY)
    assert reopened.playing["level"] == number
    assert answer.read_text() == "my work"


def test_half_done_level_is_resumed(save):
    game = DataModelling(save, lambda: TODAY)
    game.start(BUILD, "practice")
    before = game.show()
    answer = game.answer_path(BUILD)
    answer.write_text("select 1 as mine;")
    reopened = DataModelling(save, lambda: TODAY)
    assert reopened.show() == before
    assert reopened.playing["seed"] == game.playing["seed"]
    assert answer.read_text() == "select 1 as mine;"


def test_restart_keeps_other_files_in_the_level_folder(save):
    game = DataModelling(save, lambda: TODAY)
    game.start(BUILD, "practice")
    notes = save / f"{BUILD:02d}" / "notes.txt"
    notes.write_text("mine")
    game.type("restart")
    assert notes.read_text() == "mine"


def test_restart_twice_keeps_the_first_real_answer(save):
    game = DataModelling(save, lambda: TODAY)
    game.start(BUILD, "practice")
    [solution] = (SPOILERS / f"{BUILD:02d}").glob("solution.*")
    game.answer_path(BUILD).write_text(solution.read_text())
    game.type("restart")
    previous = save / f"{BUILD:02d}" / "previous.sql"
    assert previous.read_text() == solution.read_text()
    game.type("restart")
    assert previous.read_text() == solution.read_text()
    assert game.answer_path(BUILD).read_text() == ""


def test_due_level_comes_back_as_a_review(save):
    game = DataModelling(save, lambda: TODAY)
    game.start(BUILD, "practice")
    [solution] = (SPOILERS / f"{BUILD:02d}").glob("solution.*")
    game.answer_path(BUILD).write_text(solution.read_text())
    game.state["reviews"][str(BUILD)] = {"step": 0, "due": TODAY.isoformat()}
    game.state["playing"]["solved"] = True
    assert game.advance()
    reply = game.show()
    assert reply.startswith(f"Review of level {BUILD}: ")
    assert "Terms you may need" not in reply
    assert reply.endswith(f"Your file: {save / f'{BUILD:02d}' / 'solution.sql'}")
    assert game.answer_path(BUILD).read_text() == ""
    previous = save / f"{BUILD:02d}" / "previous.sql"
    assert previous.read_text() == solution.read_text()


def test_empty_diagram_fails_the_check(save):
    game = DataModelling(save, lambda: TODAY)
    game.start(DRAW, "practice")
    out = game.type("check")
    assert out.startswith("  syntax         ok\n  tables         FAIL   ")
    assert "is done" not in out


def test_check_output(fake_game):
    fake_game.answer_path(1).write_text(
        "create table answer as select 4 + i as n from range(3) t(i)"
    )
    assert fake_game.type("check") == (
        "  a table                 ok\n"
        "  the right total         FAIL   n=4: got 4, expected 3\n"
        "                                 n=5: got 5, expected 3\n"
        "                                 3 failing rows"
    )
    fake_game.answer_path(1).write_text("create table answer as from numbers")
    assert fake_game.type("check") == (
        "  a table                 ok\n"
        "  the right total         ok\n"
        "  the longest check name  ok\n"
        "\n"
        "Level 1 is done. Type next."
    )


def test_error_in_solution_fails_the_check(fake_game):
    fake_game.answer_path(1).write_text("selec 1")
    out = fake_game.type("check")
    assert out.startswith("  solution.sql            FAIL   Parser Error")
    assert "LINE 1: selec 1" in out
    assert "a table" not in out


def test_query_sees_seed_data_and_solution_tables(fake_game):
    fake_game.answer_path(1).write_text("create table answer as select 42 as total")
    out = fake_game.type("select total, n from answer, numbers;")
    assert "total" in out
    assert re.search(r"42 +│ +3 ", out)


def test_query_works_while_the_solution_is_broken(fake_game):
    fake_game.answer_path(1).write_text("selec 1")
    first, *rest = fake_game.type("select n + 39 as total from numbers;").splitlines()
    assert first.startswith("solution.sql: Parser Error")
    assert any("42" in line for line in rest)


def test_query_error(fake_game):
    out = fake_game.type("select * from nowhere")
    assert out.startswith("Catalog Error: Table with name nowhere does not exist!")


def test_nothing_carries_over_between_runs(fake_game):
    fake_game.type("create table extra as select 1 as n")
    assert fake_game.type("select * from extra").startswith("Catalog Error")


def test_query_on_a_draw_level(save):
    game = DataModelling(save, lambda: TODAY)
    game.start(DRAW, "practice")
    table = levels.load(DRAW)["tables"][0]["name"]
    assert "total" in game.type(f"select count(*) as total from {table}")


def test_empty_query_prints_nothing(fake_game):
    assert fake_game.type("") == ""


def test_second_game_is_refused(save, capsys):
    save.mkdir()
    with open(save / "lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        assert main(save) == 1
    assert capsys.readouterr().out == "The game is already running.\n"
    assert [path.name for path in save.iterdir()] == ["lock"]


RUNAWAY = (
    "with recursive r(n) as (select 1 union all select n + 1 from r) "
    "select count(*) from r"
)


def start_terminal(save, number):
    DataModelling(save, lambda: TODAY).start(number, "practice")
    code = (
        "import sys; from pathlib import Path; "
        "from terminal_games.dmd.main import main; "
        f"sys.exit(main(Path({str(save)!r})))"
    )
    return Terminal([sys.executable, "-c", code])


def kill(terminal):
    with suppress(ProcessLookupError):
        os.kill(terminal.pid, signal.SIGKILL)
        os.waitpid(terminal.pid, 0)


def test_terminal_session(save):
    terminal = start_terminal(save, BUILD)
    try:
        terminal.expect(f"Level {BUILD}: ")
        terminal.expect("dmd> ")
        terminal.send("select 1 as one\n")
        terminal.expect("  -> ")
        terminal.send("union all select 2;\n")
        terminal.expect("│")
        terminal.expect("dmd> ")
        terminal.send("select 3 as three\n")
        terminal.expect("  -> ")
        terminal.send("\x03")
        terminal.expect("dmd> ")
        terminal.send("exit\n")
        assert terminal.close() == 0
    finally:
        kill(terminal)


def test_terminal_empty_line_ends_a_statement(save):
    terminal = start_terminal(save, BUILD)
    try:
        terminal.expect("dmd> ")
        terminal.send("select 4 as four\n")
        terminal.expect("  -> ")
        terminal.send("\n")
        terminal.expect("│")
        terminal.expect("dmd> ")
        terminal.send("exit\n")
        assert terminal.close() == 0
    finally:
        kill(terminal)


def test_terminal_ctrl_d_exits_quietly(save):
    terminal = start_terminal(save, BUILD)
    try:
        terminal.expect("dmd> ")
        terminal.send("\x04")
        assert terminal.close() == 0
        assert "Traceback" not in terminal.output
    finally:
        kill(terminal)


def test_terminal_ctrl_c_stops_a_query(save):
    terminal = start_terminal(save, BUILD)
    try:
        terminal.expect("dmd> ")
        terminal.send(f"{RUNAWAY};\n")
        time.sleep(0.5)
        terminal.send("\x03")
        terminal.expect("Interrupted")
        terminal.expect("dmd> ")
        terminal.send("exit\n")
        assert terminal.close() == 0
    finally:
        kill(terminal)


def test_terminal_ctrl_c_stops_a_check(save):
    terminal = start_terminal(save, BUILD)
    try:
        terminal.expect("dmd> ")
        (save / f"{BUILD:02d}" / "solution.sql").write_text(
            f"create table x as {RUNAWAY};"
        )
        terminal.send("check\n")
        time.sleep(0.5)
        terminal.send("\x03")
        terminal.expect("FAIL")
        terminal.expect("Interrupted")
        terminal.expect("dmd> ")
        terminal.send("exit\n")
        assert terminal.close() == 0
    finally:
        kill(terminal)


def test_word_takes_a_semicolon(game):
    assert game.type("goal;") == game.type("goal")


def test_restart_builds_a_fresh_level_file(save):
    game = DataModelling(save, lambda: TODAY)
    game.start(BUILD, "practice")
    database = save / f"{BUILD:02d}" / "level.duckdb"
    con = duckdb.connect(str(database))
    con.execute("create table mine as select 1 as n")
    con.close()
    game.type("restart")
    con = duckdb.connect(str(database))
    tables = [name for (name,) in con.execute("show tables").fetchall()]
    con.close()
    assert "mine" not in tables


def test_right_answer_given_again_counts_once(game):
    term = ANSWERS["01"][0]
    done = "Right.\nLevel 1 is done. Type next."
    assert game.type(f"answer {term}") == done
    assert game.type(f"answer {term}") == done
    assert game.state["next_new"] == 2
