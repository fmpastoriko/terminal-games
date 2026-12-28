import json
import socketserver
import threading
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from datetime import date
from pathlib import Path, PurePosixPath
from types import ModuleType

from terminal_games.game import Game
from terminal_games.shp.puzzle import Now, Puzzle
from terminal_games.shp.world import HOME, World, clear


def inside_home(cwd: str | None) -> str | None:
    if cwd is None or not PurePosixPath(cwd).is_relative_to(HOME):
        return None
    return str(PurePosixPath(cwd).relative_to(HOME))


class ShellPuzzles(Game):
    def __init__(
        self, save: Path, levels: dict[int, ModuleType], today: Callable[[], date]
    ):
        self.levels = levels
        self.world = save / "world"
        self.world.mkdir(parents=True, exist_ok=True)
        self.here = "."
        super().__init__(
            save, {number: level.TITLE for number, level in levels.items()}, today
        )

    def make(self, playing: dict, write: bool) -> Puzzle:
        world = World(self.world, playing["seed"], write)
        return self.levels[playing["level"]].build(world)

    def build(self, playing: dict) -> None:
        clear(self.world)
        self.here = "."
        self.puzzle = self.make(playing, write=True)

    def resume(self, playing: dict) -> None:
        self.puzzle = self.make(playing, write=False)

    def handle(self, action: str, args: list[str], cwd: str | None) -> str:
        self.here = inside_home(cwd)
        return super().handle(action, args)

    def now(self) -> Now:
        return Now(self.here, self.playing["answer"])

    def solved(self) -> bool:
        return self.puzzle.solved(self.now())

    def right(self, words: str) -> bool | None:
        if self.puzzle.answer is None:
            return None
        return words == self.puzzle.answer

    def body(self, review: bool) -> str:
        lines = []
        if self.puzzle.intro:
            lines.append(self.puzzle.intro)
        now = self.now()
        for part in self.puzzle.parts:
            lines.append(f"  [{'x' if part.met(now) else ' '}] {part.text}")
        if not review:
            level = self.levels[self.playing["level"]]
            lines.append("")
            if level.NEW:
                lines.append(f"New commands: {', '.join(level.NEW)}")
            if level.USES:
                lines.append(f"Also needed: {', '.join(level.USES)}")
        return "\n".join(lines)


class Handler(socketserver.StreamRequestHandler):
    def handle(self) -> None:
        request = json.loads(self.rfile.readline())
        with self.server.lock:
            reply = self.server.game.handle(
                request["action"], request["args"], request["cwd"]
            )
        self.wfile.write(reply.encode(errors="replace"))


class Server(socketserver.ThreadingUnixStreamServer):
    daemon_threads = True

    def __init__(self, path: Path, game: Game):
        super().__init__(str(path), Handler)
        self.game = game
        self.lock = threading.Lock()


@contextmanager
def serve(game: Game) -> Iterator[None]:
    path = game.save / "run" / "game.sock"
    path.parent.mkdir(exist_ok=True)
    path.unlink(missing_ok=True)
    with Server(path, game) as server:
        threading.Thread(target=server.serve_forever, args=[0.05], daemon=True).start()
        try:
            yield
        finally:
            server.shutdown()
            path.unlink(missing_ok=True)
