import fcntl
import random
from collections.abc import Callable
from datetime import date
from pathlib import Path

from terminal_games import progress

ROOT = Path(__file__).resolve().parents[2]
WORDS = ("goal", "next", "answer", "restart", "skip", "levels", "level")


class Game:
    def __init__(self, save: Path, titles: dict[int, str], today: Callable[[], date]):
        self.save = save
        self.titles = titles
        self.today = today
        save.mkdir(parents=True, exist_ok=True)
        self.state = progress.load(save)
        if self.playing:
            self.resume(self.playing)
        if not self.playing or self.playing["solved"]:
            self.advance()

    def build(self, playing: dict) -> None:
        raise NotImplementedError

    def resume(self, playing: dict) -> None:
        raise NotImplementedError

    def solved(self) -> bool:
        raise NotImplementedError

    def right(self, words: str) -> bool | None:
        raise NotImplementedError

    def body(self, review: bool) -> str:
        raise NotImplementedError

    @property
    def playing(self) -> dict | None:
        return self.state["playing"]

    def start(self, level: int, mode: str, seed: int | None = None) -> None:
        playing = {
            "level": level,
            "mode": mode,
            "seed": random.randrange(1_000_000) if seed is None else seed,
            "solved": False,
            "answer": None,
        }
        self.build(playing)
        self.state["playing"] = playing
        progress.store(self.save, self.state)

    def advance(self) -> bool:
        choice = progress.choose(self.state, len(self.titles), self.today())
        if choice:
            self.start(*choice)
        return choice is not None

    def all_done(self) -> str:
        due = progress.next_review(self.state)
        return f"All {len(self.titles)} levels are done. Next review: {due}."

    def move_on(self) -> str:
        return self.show() if self.advance() else self.all_done()

    def handle(self, action: str, args: list[str]) -> str:
        words = " ".join(args).strip()
        match action:
            case "check":
                return self.check()
            case "goal":
                return self.show()
            case "next":
                return self.next()
            case "answer":
                return self.answer(words)
            case "restart":
                return self.restart()
            case "skip":
                return self.skip()
            case "levels":
                return self.list_levels()
            case "level":
                return self.practice(words)
        raise ValueError(action)

    def check(self) -> str:
        playing = self.playing
        if playing["solved"] or not self.solved():
            return ""
        return self.finish()

    def finish(self) -> str:
        playing = self.playing
        if not playing["solved"]:
            progress.solve(self.state, self.today())
            progress.store(self.save, self.state)
        return f"Level {playing['level']} is done. Type next."

    def show(self) -> str:
        playing = self.playing
        review = playing["mode"] == "review"
        kind = "Review of level" if review else "Level"
        heading = f"{kind} {playing['level']}: {self.titles[playing['level']]}"
        return "\n".join([heading, "", self.body(review)])

    def next(self) -> str:
        self.check()
        playing = self.playing
        if not playing["solved"]:
            return f"Level {playing['level']} is not done yet."
        return self.move_on()

    def answer(self, words: str) -> str:
        given = words.lower()
        correct = self.right(given)
        if correct is None:
            return "This level has no question."
        self.playing["answer"] = given
        progress.store(self.save, self.state)
        return "Right." if correct else "Wrong answer."

    def restart(self) -> str:
        playing = self.playing
        mode = "practice" if playing["solved"] else playing["mode"]
        self.start(playing["level"], mode, playing["seed"])
        return self.show()

    def skip(self) -> str:
        playing = self.playing
        if playing["mode"] != "review":
            return "Only reviews can be skipped."
        if not playing["solved"]:
            progress.skip_review(self.state, self.today())
            progress.store(self.save, self.state)
        return self.move_on()

    def list_levels(self) -> str:
        width = max(len(title) for title in self.titles.values())
        return "\n".join(
            f"{number:>2}  {title:<{width}}  {self.status(number)}"
            for number, title in self.titles.items()
        )

    def status(self, number: int) -> str:
        playing = self.playing
        if playing["level"] == number and not playing["solved"]:
            return "playing"
        review = self.state["reviews"].get(str(number))
        return f"done, next review {review['due']}" if review else "locked"

    def practice(self, words: str) -> str:
        if not words:
            return "Type a level number, like level 3."
        number = int(words) if words.isdecimal() else None
        if number not in self.titles:
            return f"Level {words} does not exist."
        if str(number) not in self.state["reviews"]:
            return f"Level {number} is locked."
        self.start(number, "practice")
        return self.show()


def run(save: Path, make: Callable[[Path], Game], play: Callable[[Game], int]) -> int:
    save.mkdir(parents=True, exist_ok=True)
    with open(save / "lock", "w") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print("The game is already running.")
            return 1
        game = make(save)
        if game.playing["solved"]:
            print(game.all_done())
        return play(game)
