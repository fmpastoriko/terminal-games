from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

import pytest
from conftest import LEVELS

from terminal_games.shp.puzzle import Now
from terminal_games.shp.server import ShellPuzzles, serve
from terminal_games.shp.world import World

SEEDS = [1, 2, 3]


def goals(puzzle):
    texts = [part.text for part in puzzle.parts]
    return puzzle.intro, texts, puzzle.answer, puzzle.solution, puzzle.wrong


def snapshot(folder: Path):
    return {
        path: (path.lstat().st_mtime_ns, path.lstat().st_mode, path.is_dir())
        for path in [folder, *folder.rglob("*")]
    }


def test_level_numbers_have_no_gap():
    assert len(LEVELS) >= 10
    assert list(LEVELS) == list(range(1, len(LEVELS) + 1))


@pytest.mark.parametrize("number", LEVELS)
def test_scripts(tmp_path, shell, number):
    done = f"Level {number} is done. Type next."

    def play(seed, pick):
        game = ShellPuzzles(
            tmp_path / f"{seed}-{pick}", LEVELS, lambda: date(2026, 12, 28)
        )
        game.start(number, "new", seed)
        assert len(game.puzzle.wrong) == 2
        script = [":", *game.puzzle.wrong, game.puzzle.solution][pick]
        with serve(game):
            output = shell(game.save, script)
        assert "No such file" not in output, script
        return done in output, game.state["playing"]["solved"]

    runs = [(seed, pick) for seed in SEEDS for pick in range(4)]
    with ThreadPoolExecutor(6) as pool:
        results = dict(zip(runs, pool.map(lambda run: play(*run), runs), strict=True))
    assert results == {(seed, pick): (pick == 3, pick == 3) for seed, pick in runs}


@pytest.mark.parametrize("number", LEVELS)
def test_seeds(tmp_path, number):
    def build(folder, seed):
        root = tmp_path / folder
        root.mkdir()
        return goals(LEVELS[number].build(World(root, seed)))

    first = [build(f"first{seed}", seed) for seed in SEEDS]
    again = [build(f"again{seed}", seed) for seed in SEEDS]
    assert first == again
    assert all(first[a] != first[b] for a, b in [(0, 1), (0, 2), (1, 2)])


@pytest.mark.parametrize("seed", SEEDS)
@pytest.mark.parametrize("number", LEVELS)
def test_rebuild_without_writing(tmp_path, number, seed):
    built = LEVELS[number].build(World(tmp_path, seed))
    before = snapshot(tmp_path)
    rebuilt = LEVELS[number].build(World(tmp_path, seed, write=False))
    assert goals(rebuilt) == goals(built)
    assert snapshot(tmp_path) == before
    now = Now(".", None)
    ticks = [[part.met(now) for part in puzzle.parts] for puzzle in (built, rebuilt)]
    assert ticks[0] == ticks[1]


def test_answers_are_lower_case(tmp_path):
    for level in LEVELS.values():
        answer = level.build(World(tmp_path, 1, write=False)).answer
        assert answer is None or answer == answer.strip().lower()


def test_commands_build_on_each_other():
    for number in LEVELS:
        level = LEVELS[number]
        earlier = [name for n in range(1, number) for name in LEVELS[n].NEW]
        later = [
            name for n in range(number + 1, len(LEVELS) + 1) for name in LEVELS[n].USES
        ]
        assert set(level.USES) <= set(earlier)
        if number >= 3:
            assert len(level.USES) >= 2
        if number <= len(LEVELS) - 10:
            assert set(level.NEW) <= set(later)
