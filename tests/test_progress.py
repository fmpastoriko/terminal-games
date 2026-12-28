import json
from datetime import date, timedelta

import pytest

from terminal_games import progress

TODAY = date(2026, 12, 28)


def state(next_new=1, reviews=(), in_a_row=0, playing=None):
    return {
        "next_new": next_new,
        "reviews": {
            str(level): {
                "step": step,
                "due": (TODAY + timedelta(days=days)).isoformat(),
            }
            for level, step, days in reviews
        },
        "reviews_in_a_row": in_a_row,
        "playing": playing,
    }


def playing(level, mode):
    return {"level": level, "mode": mode, "seed": 1, "solved": False, "answer": None}


def test_fresh_state_starts_with_level_1(tmp_path):
    fresh = progress.load(tmp_path)
    assert fresh == state()
    assert progress.choose(fresh, 10, TODAY) == (1, "new")


def test_store_and_load(tmp_path):
    saved = state(4, [(1, 0, 1)], 2, playing(4, "new"))
    progress.store(tmp_path, saved)
    assert progress.load(tmp_path) == saved
    assert json.loads((tmp_path / "progress.json").read_text()) == saved
    assert [path.name for path in tmp_path.iterdir()] == ["progress.json"]


def test_new_level_solved():
    current = state(4, in_a_row=3, playing=playing(4, "new"))
    progress.solve(current, TODAY)
    assert current["playing"]["solved"]
    assert current["next_new"] == 5
    assert current["reviews"] == {"4": {"step": 0, "due": "2026-12-29"}}
    assert current["reviews_in_a_row"] == 0


@pytest.mark.parametrize(
    ("step", "new_step", "days"),
    [(0, 1, 3), (1, 2, 7), (2, 3, 21), (3, 4, 60), (4, 4, 60)],
)
def test_review_solved(step, new_step, days):
    current = state(4, [(2, step, 0)], 1, playing(2, "review"))
    progress.solve(current, TODAY)
    due = (TODAY + timedelta(days=days)).isoformat()
    assert current["reviews"]["2"] == {"step": new_step, "due": due}
    assert current["reviews_in_a_row"] == 2
    assert current["next_new"] == 4


def test_review_skipped():
    current = state(4, [(2, 3, 0)], 1, playing(2, "review"))
    progress.skip_review(current, TODAY)
    assert current["playing"]["solved"]
    assert current["reviews"]["2"] == {"step": 0, "due": "2026-12-29"}
    assert current["reviews_in_a_row"] == 2
    assert progress.choose(current, 10, TODAY) == (4, "new")


def test_practice_changes_nothing():
    current = state(4, [(2, 3, 5)], 1, playing(2, "practice"))
    progress.solve(current, TODAY)
    assert current == state(
        4, [(2, 3, 5)], 1, {**playing(2, "practice"), "solved": True}
    )


def test_review_comes_due():
    current = state(4, [(2, 0, 1)])
    assert progress.choose(current, 10, TODAY) == (4, "new")
    assert progress.choose(current, 10, TODAY + timedelta(days=1)) == (2, "review")
    assert progress.choose(current, 10, TODAY + timedelta(days=9)) == (2, "review")


def test_oldest_review_first_then_lowest_number():
    assert progress.choose(state(12, [(2, 0, -1), (3, 0, -2)]), 20, TODAY)[0] == 3
    assert progress.choose(state(12, [(10, 0, -1), (9, 0, -1)]), 20, TODAY)[0] == 9


def test_new_level_after_three_reviews_in_a_row():
    reviews = [(level, 0, 0) for level in range(1, 6)]
    current = state(6, reviews)
    order = []
    for _ in range(5):
        level, mode = progress.choose(current, 10, TODAY)
        order.append((level, mode))
        current["playing"] = playing(level, mode)
        progress.solve(current, TODAY)
    assert order == [
        (1, "review"),
        (2, "review"),
        (3, "review"),
        (6, "new"),
        (4, "review"),
    ]


def test_reviews_continue_when_no_new_level_is_left():
    current = state(11, [(level, 0, 0) for level in range(1, 11)], in_a_row=7)
    assert progress.choose(current, 10, TODAY) == (1, "review")


def test_everything_finished():
    current = state(11, [(level, 0, level) for level in range(1, 11)])
    assert progress.choose(current, 10, TODAY) is None
    assert progress.next_review(current) == "2026-12-29"
