import json
import os
from datetime import date, timedelta
from pathlib import Path

INTERVALS = [1, 3, 7, 21, 60]
MAX_REVIEWS_IN_A_ROW = 3


def load(save: Path) -> dict:
    path = save / "progress.json"
    if path.exists():
        return json.loads(path.read_text())
    return {"next_new": 1, "reviews": {}, "reviews_in_a_row": 0, "playing": None}


def store(save: Path, state: dict) -> None:
    temporary = save / "progress.json.tmp"
    temporary.write_text(json.dumps(state, indent=2) + "\n")
    os.replace(temporary, save / "progress.json")


def schedule(state: dict, level: int, step: int, today: date) -> None:
    due = today + timedelta(days=INTERVALS[step])
    state["reviews"][str(level)] = {"step": step, "due": due.isoformat()}


def solve(state: dict, today: date) -> None:
    playing = state["playing"]
    playing["solved"] = True
    level = playing["level"]
    if playing["mode"] == "new":
        schedule(state, level, 0, today)
        state["next_new"] += 1
        state["reviews_in_a_row"] = 0
    elif playing["mode"] == "review":
        step = state["reviews"][str(level)]["step"] + 1
        schedule(state, level, min(step, len(INTERVALS) - 1), today)
        state["reviews_in_a_row"] += 1


def skip_review(state: dict, today: date) -> None:
    state["playing"]["solved"] = True
    schedule(state, state["playing"]["level"], 0, today)
    state["reviews_in_a_row"] += 1


def choose(state: dict, last_level: int, today: date) -> tuple[int, str] | None:
    due = sorted(
        (review["due"], int(level))
        for level, review in state["reviews"].items()
        if review["due"] <= today.isoformat()
    )
    has_new = state["next_new"] <= last_level
    if due and (state["reviews_in_a_row"] < MAX_REVIEWS_IN_A_ROW or not has_new):
        return due[0][1], "review"
    if has_new:
        return state["next_new"], "new"
    return None


def next_review(state: dict) -> str:
    return min(review["due"] for review in state["reviews"].values())
