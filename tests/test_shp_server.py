import fcntl
import json
import re
import subprocess
import sys
import time
from datetime import date
from types import SimpleNamespace

import pytest
from conftest import LEVELS, Terminal

from terminal_games import progress
from terminal_games.shp.puzzle import Part, Puzzle
from terminal_games.shp.server import ShellPuzzles, inside_home, serve
from terminal_games.shp.world import World

TODAY = date(2026, 12, 28)
HOME = "/home/player"


def make_level(number):
    def build(world):
        name, secret = world.words(2)
        parts = [Part(f"Make {name}.", lambda now: world.is_folder(name))]
        if number == 2:
            parts.append(Part("Answer.", lambda now: now.answer == secret))
        world.file("start.txt", f"{name}\n")
        return Puzzle(parts, name, [], answer=secret if number == 2 else None)

    return SimpleNamespace(TITLE=f"Title {number}", NEW=["a"], USES=["b"], build=build)


FAKES = {number: make_level(number) for number in range(1, 11)}


class Player:
    def __init__(self, save):
        self.save = save
        self.today = TODAY
        self.open()

    def open(self):
        self.game = ShellPuzzles(self.save, FAKES, lambda: self.today)

    def type(self, line, cwd=HOME):
        action, *args = line.split(" ")
        return self.game.handle(action, args, cwd)

    @property
    def playing(self):
        return self.game.state["playing"]

    def files(self):
        return sorted(path.name for path in self.game.world.iterdir())

    def solve(self):
        (self.game.world / self.game.puzzle.solution).mkdir()
        if self.game.puzzle.answer:
            self.type(f"answer {self.game.puzzle.answer}")
        return self.type("check")

    def finish_all(self):
        for _ in FAKES:
            self.solve()
            message = self.type("next")
        return message


@pytest.fixture
def player(tmp_path):
    return Player(tmp_path)


def test_check_speaks_once(player):
    assert player.type("check") == ""
    assert player.solve() == "Level 1 is done. Type next."
    assert player.type("check") == ""


def test_goal_shows_the_level_with_ticks(tmp_path):
    game = ShellPuzzles(tmp_path, LEVELS, lambda: TODAY)
    game.start(5, "new", 1)
    (game.world / "picked").mkdir()
    assert game.handle("goal", [], HOME) == (
        "Level 5: First and last\n"
        "\n"
        "The first line of server.log names a folder in data. "
        "The last line names a file in that folder.\n"
        "  [x] Make a folder called picked.\n"
        "  [ ] Copy that file into picked.\n"
        "\n"
        "New commands: head, tail\n"
        "Also needed: ls, mkdir, cp"
    )


def test_goal_leaves_out_empty_command_lines(tmp_path):
    game = ShellPuzzles(tmp_path, LEVELS, lambda: TODAY)
    game.start(1, "new")
    assert game.handle("goal", [], HOME).endswith("\n\nNew commands: cp, mv")
    game.start(10, "new")
    assert "New commands" not in game.handle("goal", [], HOME)


def test_goal_in_a_review_hides_the_commands(player):
    player.solve()
    player.today = date(2026, 12, 29)
    name = player.type("next").split("Make ")[1].split(".")[0]
    assert player.type("goal") == f"Review of level 1: Title 1\n\n  [ ] Make {name}."


def test_next(player):
    assert player.type("next") == "Level 1 is not done yet."
    player.solve()
    assert player.type("next").startswith("Level 2: Title 2\n")
    assert player.files() == ["start.txt"]


def test_next_on_the_same_line_as_the_last_step(player):
    (player.game.world / player.game.puzzle.solution).mkdir()
    assert player.type("next", "/").startswith("Level 2: Title 2\n")
    assert player.game.state["next_new"] == 2


def test_next_with_nothing_left(player):
    message = "All 10 levels are done. Next review: 2026-12-29."
    assert player.finish_all() == message
    assert player.type("next") == message
    assert player.playing["level"] == 10


def test_answer(player):
    assert player.type("answer x") == "This level has no question."
    player.solve()
    player.type("next")
    secret = player.game.puzzle.answer
    assert player.type("answer nothing") == "Wrong answer."
    assert player.type("answer") == "Wrong answer."
    assert player.type(f"answer   {secret.upper()}  ") == "Right."
    player.open()
    assert "[x] Answer." in player.type("goal")
    assert player.type("answer nothing") == "Wrong answer."
    assert "[ ] Answer." in player.type("goal")


def test_restart(player):
    player.solve()
    player.type("next")
    before = player.type("goal")
    seed = player.playing["seed"]
    (player.game.world / "start.txt").unlink()
    (player.game.world / "junk").mkdir()
    player.type(f"answer {player.game.puzzle.answer}")
    assert player.type("restart") == before
    assert player.playing["seed"] == seed
    assert player.playing["answer"] is None
    assert player.files() == ["start.txt"]


def test_restart_of_a_solved_level_counts_once(player):
    player.solve()
    player.type("restart")
    assert player.playing["mode"] == "practice"
    assert player.solve() == "Level 1 is done. Type next."
    assert player.game.state["next_new"] == 2


def test_skip(player):
    assert player.type("skip") == "Only reviews can be skipped."
    player.solve()
    player.today = date(2026, 12, 29)
    player.type("next")
    assert player.type("skip").startswith("Level 2: Title 2\n")
    review = progress.load(player.save)["reviews"]["1"]
    assert review == {"step": 0, "due": "2026-12-30"}


def test_skip_after_solving_keeps_the_review(player):
    player.solve()
    player.today = date(2026, 12, 29)
    player.type("next")
    player.solve()
    assert player.type("skip").startswith("Level 2: Title 2\n")
    assert player.game.state["reviews"]["1"] == {"step": 1, "due": "2027-01-01"}


def test_skip_with_nothing_left(player):
    player.finish_all()
    player.today = date(2026, 12, 29)
    assert player.type("next").startswith("Review of level 1:")
    for number in range(2, 11):
        assert player.type("skip").startswith(f"Review of level {number}:")
    assert player.type("skip") == "All 10 levels are done. Next review: 2026-12-30."
    reviews = json.loads(json.dumps(player.game.state["reviews"]))
    assert player.type("next") == "All 10 levels are done. Next review: 2026-12-30."
    assert player.solve() == ""
    assert player.game.state["reviews"] == reviews
    player.open()
    assert player.playing["solved"]


def test_failed_start_keeps_the_old_level(player, monkeypatch):
    player.solve()

    def fail(folder):
        raise OSError("disk gone")

    monkeypatch.setattr("terminal_games.shp.server.clear", fail)
    with pytest.raises(OSError):
        player.type("next")
    assert player.playing["level"] == 1
    assert player.playing["solved"]
    monkeypatch.undo()
    assert player.type("next").startswith("Level 2: Title 2\n")


def test_next_after_the_last_step_in_the_sandbox(tmp_path, shell):
    game = ShellPuzzles(tmp_path, LEVELS, lambda: TODAY)
    game.state["next_new"] = 2
    game.start(2, "new", 1)
    with serve(game):
        output = shell(tmp_path, f"{game.puzzle.solution}; next; pwd")
    assert "Level 3: Hidden file" in output
    assert "/home/player\n" in output
    assert "is not done yet" not in output


def test_levels(player):
    player.solve()
    player.type("next")
    lines = player.type("levels").splitlines()
    assert len(lines) == 10
    assert lines[0] == " 1  Title 1   done, next review 2026-12-29"
    assert lines[1] == " 2  Title 2   playing"
    assert lines[2] == " 3  Title 3   locked"
    assert lines[9] == "10  Title 10  locked"


def test_level(player):
    assert player.type("level 1") == "Level 1 is locked."
    player.solve()
    player.type("next")
    state = json.loads(json.dumps(player.game.state))
    assert player.type("level 7") == "Level 7 is locked."
    assert player.type("level 11") == "Level 11 does not exist."
    assert player.type("level 0") == "Level 0 does not exist."
    assert player.type("level x") == "Level x does not exist."
    assert player.type("level") == "Type a level number, like level 3."
    assert player.game.state == state
    shown = player.type("level 1")
    assert shown.startswith("Level 1: Title 1\n")
    assert shown.endswith("New commands: a\nAlso needed: b")
    assert player.solve() == "Level 1 is done. Type next."
    assert player.game.state["reviews"] == state["reviews"]
    assert player.type("next").startswith("Level 2: Title 2\n")


def test_every_start_gets_a_new_seed(player):
    seeds = [player.playing["seed"]]
    player.solve()
    for _ in range(3):
        player.type("level 1")
        seeds.append(player.playing["seed"])
    assert len(set(seeds)) == 4


def test_half_done_level_is_resumed(player):
    before = player.type("goal")
    seed = player.playing["seed"]
    (player.game.world / "mine").mkdir()
    (player.game.world / "start.txt").write_text("changed\n")
    player.open()
    assert player.type("goal") == before
    assert player.playing["seed"] == seed
    assert player.files() == ["mine", "start.txt"]
    assert (player.game.world / "start.txt").read_text() == "changed\n"
    assert player.solve() == "Level 1 is done. Type next."


def test_solved_level_is_saved_before_next(player):
    player.solve()
    saved = progress.load(player.save)
    assert saved["playing"]["solved"]
    assert saved["next_new"] == 2
    player.open()
    assert player.type("goal").startswith("Level 2: Title 2\n")


def test_opening_with_nothing_left_keeps_the_last_level(player):
    player.finish_all()
    player.open()
    assert player.playing["solved"]
    assert player.type("goal").startswith("Level 10: Title 10\n")
    player.today = date(2026, 12, 29)
    player.open()
    assert player.type("goal").startswith("Review of level 1: Title 1\n")


def test_folder_is_relative_to_home():
    assert inside_home(HOME) == "."
    assert inside_home(f"{HOME}/a/b") == "a/b"
    assert inside_home("/home/player2") is None
    assert inside_home("/") is None
    assert inside_home(None) is None


def test_words_work_in_the_sandbox(player, shell):
    script = "mkdir gone; cd gone; rmdir ../gone; goal; cd ~; next; levels; level 9"
    with serve(player.game):
        output = shell(player.save, script)
        manual = shell(player.save, "man cp | head -n 1; whoami")
    assert output.count("Level 1: Title 1") == 2
    assert "Level 1 is not done yet." in output
    assert "10  Title 10  locked" in output
    assert "Level 9 is locked." in output
    assert "CP(1)" in manual
    assert "player\n" in manual
    assert player.files() == ["start.txt"]


def test_game_that_is_not_running(player, shell):
    (player.save / "run").mkdir()
    output = shell(player.save, "next; restart; answer x")
    assert output == "The game is not running.\n"


@pytest.fixture
def play(tmp_path):
    code = (
        "import sys; from pathlib import Path; "
        "from terminal_games.shp.main import main; "
        f"sys.exit(main(Path({str(tmp_path / 'save')!r})))"
    )
    return [sys.executable, "-c", code]


def test_second_game_is_refused(play, tmp_path):
    save = tmp_path / "save"
    save.mkdir()
    with open(save / "lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        result = subprocess.run(
            play, cwd="/", capture_output=True, text=True, timeout=20, check=False
        )
    assert result.returncode == 1
    assert result.stdout == "The game is already running.\n"
    assert [path.name for path in save.iterdir()] == ["lock"]


def test_start_with_nothing_left(play, tmp_path):
    save = tmp_path / "save"
    save.mkdir()
    reviews = {str(level): {"step": 4, "due": "2999-01-01"} for level in LEVELS}
    playing = {"level": 10, "mode": "new", "seed": 1, "solved": True, "answer": None}
    state = {"next_new": len(LEVELS) + 1, "reviews": reviews, "reviews_in_a_row": 0}
    progress.store(save, {**state, "playing": playing})
    result = subprocess.run(
        play,
        input="exit 0\n",
        capture_output=True,
        text=True,
        timeout=20,
        check=False,
    )
    assert result.returncode == 0
    message = f"All {len(LEVELS)} levels are done. Next review: 2999-01-01."
    assert message in result.stdout
    assert "Level 10: Everything so far" in result.stdout


def test_terminal_session(play, tmp_path):
    save = tmp_path / "save"
    terminal = Terminal(play)
    terminal.expect("Level 1: Copy and move")
    terminal.expect("$ ")
    seed = progress.load(save)["playing"]["seed"]
    solution = LEVELS[1].build(World(save / "world", seed, write=False)).solution
    terminal.send(f"{solution}\n")
    terminal.expect("Level 1 is done. Type next.")
    terminal.expect("$ ")
    terminal.send("next\n")
    terminal.expect("Level 2: Look around")
    terminal.expect("$ ")
    started = time.monotonic()
    terminal.send("echo rea''dy; sleep 60\n")
    terminal.expect("ready")
    time.sleep(0.3)
    terminal.send("\x03")
    terminal.expect("$ ")
    terminal.send("echo sta''tus $?\n")
    terminal.expect("status 130")
    assert time.monotonic() - started < 15
    terminal.expect("$ ")
    terminal.send("exit 7\n")
    assert terminal.close() == 7
    assert not re.search("Traceback|Error", terminal.output)
    state = progress.load(save)
    assert state["next_new"] == 2
    assert state["playing"]["level"] == 2
    assert not (save / "world" / ".bash_history").exists()
    assert not (save / "run" / "game.sock").exists()
