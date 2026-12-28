import readline
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager, suppress
from datetime import date
from pathlib import Path

import duckdb

from terminal_games.dmd import erd, levels
from terminal_games.game import ROOT, WORDS, Game, run

ANSWER_FILES = {"build": ("solution.sql", ""), "draw": ("erd.mmd", "erDiagram\n")}
TERMS = "Terms you may need"
EXTRA_WORDS = ("check", "exit")
PROMPT = "dmd> "
CONTINUE = "  -> "


def command_words(line: str) -> list[str]:
    return line.strip().rstrip("; ").split()


def build_results(con, level, solution):
    try:
        con.execute(solution)
    except duckdb.Error as error:
        yield "solution.sql", str(error).splitlines()
        return
    yield from levels.run_checks(con, level["checks"])


def check_names(level):
    if level["kind"] == "build":
        return [check["name"] for check in level["checks"]]
    return erd.NAMES


def result_lines(found, names):
    width = max(map(len, names))
    lines = []
    passed = True
    for name, failure in found:
        label = f"  {name:<{width}}  "
        if not failure:
            lines.append(f"{label}ok")
            continue
        passed = False
        label += "FAIL   "
        lines.append(label + failure[0])
        lines.extend(f"{'':<{len(label)}}{line}".rstrip() for line in failure[1:])
    return lines, passed


class DataModelling(Game):
    def __init__(self, save: Path, today: Callable[[], date]):
        self.con = None
        super().__init__(
            save,
            {number: levels.load(number)["title"] for number in levels.numbers()},
            today,
        )

    @property
    def level(self) -> dict:
        return levels.load(self.playing["level"])

    @contextmanager
    def data(self):
        with levels.connect(self.playing["level"]) as self.con:
            yield self.con

    def interrupt(self) -> None:
        if self.con:
            with suppress(duckdb.Error):
                self.con.interrupt()

    def folder(self, number: int) -> Path:
        return self.save / f"{number:02d}"

    def answer_path(self, number: int) -> Path:
        name, _ = ANSWER_FILES[levels.load(number)["kind"]]
        return self.folder(number) / name

    def resume(self, playing: dict) -> None:
        number = playing["level"]
        kind = levels.load(number)["kind"]
        if kind not in ANSWER_FILES:
            return
        folder = self.folder(number)
        folder.mkdir(parents=True, exist_ok=True)
        database = folder / "level.duckdb"
        if not database.exists():
            levels.connect(number, database).close()
        name, starter = ANSWER_FILES[kind]
        if not (folder / name).exists():
            (folder / name).write_text(starter)

    def build(self, playing: dict) -> None:
        number = playing["level"]
        kind = levels.load(number)["kind"]
        if kind in ANSWER_FILES:
            folder = self.folder(number)
            folder.mkdir(parents=True, exist_ok=True)
            (folder / "level.duckdb").unlink(missing_ok=True)
            (folder / "level.duckdb.wal").unlink(missing_ok=True)
            name, starter = ANSWER_FILES[kind]
            answer = folder / name
            if answer.exists() and answer.read_text() != starter:
                answer.rename(answer.with_name(f"previous{answer.suffix}"))
        self.resume(playing)

    def results(self) -> list:
        number = self.playing["level"]
        level = self.level
        text = self.answer_path(number).read_text()
        with self.data() as con:
            if level["kind"] == "build":
                return list(build_results(con, level, text))
            return list(erd.run_checks(con, level, text))

    def solved(self) -> bool:
        level = self.level
        if level["kind"] == "name":
            term = self.playing["answer"]
            return term is not None and levels.is_term(level, term)
        return all(failure is None for _, failure in self.results())

    def right(self, words: str) -> bool | None:
        level = self.level
        if level["kind"] != "name":
            return None
        return levels.is_term(level, words)

    def body(self, review: bool) -> str:
        number = self.playing["level"]
        text = levels.goal(number).rstrip()
        if review:
            text = text.split(f"\n{TERMS}", 1)[0].rstrip()
        if self.level["kind"] in ANSWER_FILES:
            text += f"\n\nYour file: {self.answer_path(number).absolute()}"
        return text

    def answer(self, words: str) -> str:
        reply = super().answer(words)
        if self.right(words.lower()):
            return f"{reply}\n{self.finish()}"
        return reply

    def report(self) -> str:
        level = self.level
        if level["kind"] == "name":
            return "This level has no check. Type answer and the term."
        lines, passed = result_lines(self.results(), check_names(level))
        if passed:
            lines += ["", self.finish()]
        return "\n".join(lines)

    def query(self, sql: str) -> str:
        number = self.playing["level"]
        level = self.level
        if level["kind"] == "name":
            return "This level has no data."
        replies = []
        with self.data() as con:
            if level["kind"] == "build":
                try:
                    con.execute(self.answer_path(number).read_text())
                except duckdb.Error as error:
                    replies.append(f"solution.sql: {str(error).splitlines()[0]}")
            try:
                result = con.sql(sql)
                if result is not None:
                    replies.append(str(result))
            except duckdb.Error as error:
                replies.append(str(error))
        return "\n".join(replies)

    def type(self, line: str) -> str:
        words = command_words(line)
        if not words:
            return ""
        if words[0] in WORDS:
            return self.handle(words[0], words[1:])
        if words[0] == "check":
            return self.report()
        return self.query(line)


def needs_more(lines: list[str]) -> bool:
    words = command_words(lines[0])
    if not words or words[0] in (*WORDS, *EXTRA_WORDS):
        return False
    return not lines[-1].rstrip().endswith(";")


def reply_to(game: DataModelling, line: str) -> str:
    with ThreadPoolExecutor(1) as pool:
        reply = pool.submit(game.type, line)
        while True:
            try:
                return reply.result()
            except KeyboardInterrupt:
                game.interrupt()


def read_statement() -> str | None:
    try:
        lines = [input(PROMPT)]
        while needs_more(lines):
            more = input(CONTINUE)
            if not more.strip():
                break
            lines.append(more)
    except KeyboardInterrupt:
        print()
        return None
    return "\n".join(lines)


def play(game: DataModelling) -> int:
    readline.set_auto_history(True)
    print(game.show())
    while True:
        try:
            line = read_statement()
        except EOFError:
            print()
            return 0
        if line is None:
            continue
        if command_words(line)[:1] == ["exit"]:
            return 0
        reply = reply_to(game, line)
        if reply:
            print(reply)


def make(save: Path) -> DataModelling:
    return DataModelling(save, date.today)


def main(save: Path = ROOT / "save" / "dmd") -> int:
    return run(save, make, play)
