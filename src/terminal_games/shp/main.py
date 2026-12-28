import signal
import subprocess
from datetime import date
from pathlib import Path

from terminal_games.game import ROOT, Game, run
from terminal_games.shp.puzzle import load_levels
from terminal_games.shp.sandbox import command
from terminal_games.shp.server import ShellPuzzles, serve


def make(save: Path) -> ShellPuzzles:
    return ShellPuzzles(save, load_levels(ROOT / "levels" / "shp"), date.today)


def play(game: Game) -> int:
    signal.signal(signal.SIGINT, lambda *_: None)
    with serve(game):
        return subprocess.run(command(game.save), check=False).returncode


def main(save: Path = ROOT / "save" / "shp") -> int:
    return run(save, make, play)
