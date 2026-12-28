import importlib.util
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from types import ModuleType


@dataclass(frozen=True)
class Now:
    cwd: str | None
    answer: str | None


@dataclass(frozen=True)
class Part:
    text: str
    check: Callable[[Now], bool]

    def met(self, now: Now) -> bool:
        try:
            return self.check(now)
        except (OSError, UnicodeDecodeError):
            return False


@dataclass(frozen=True)
class Puzzle:
    parts: list[Part]
    solution: str
    wrong: list[str]
    intro: str = ""
    answer: str | None = None

    def solved(self, now: Now) -> bool:
        return all(part.met(now) for part in self.parts)


def load_level(path: Path) -> ModuleType:
    spec = importlib.util.spec_from_file_location(f"level_{path.stem}", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load_levels(folder: Path) -> dict[int, ModuleType]:
    return {
        int(path.stem): load_level(path)
        for path in sorted(folder.glob("[0-9][0-9].py"))
    }
