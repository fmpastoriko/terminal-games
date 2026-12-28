import os
import pty
import select
import subprocess
import time
from pathlib import Path

import pytest

from terminal_games.shp.puzzle import load_levels
from terminal_games.shp.sandbox import command

ROOT = Path(__file__).resolve().parent.parent
LEVELS = load_levels(ROOT / "levels" / "shp")


@pytest.fixture
def shell():
    def run(save, script):
        script = f"source /run/game/shell/rc; {script}\n_game check"
        result = subprocess.run(
            command(save, ["bash", "-c", script]),
            capture_output=True,
            text=True,
            timeout=20,
            check=False,
        )
        return result.stdout + result.stderr

    return run


class Terminal:
    def __init__(self, program):
        self.output = ""
        self.pid, self.fd = pty.fork()
        if self.pid == 0:
            os.chdir("/")
            os.execv(program[0], program)

    def read(self):
        if not select.select([self.fd], [], [], 0.1)[0]:
            return False
        try:
            data = os.read(self.fd, 65536)
        except OSError:
            return False
        self.output += data.decode()
        return bool(data)

    def expect(self, text):
        deadline = time.monotonic() + 15
        while text not in self.output:
            assert time.monotonic() < deadline, (text, self.output)
            self.read()
        self.output = self.output.split(text, 1)[1]

    def send(self, text):
        os.write(self.fd, text.encode())

    def close(self):
        deadline = time.monotonic() + 15
        while True:
            self.read()
            pid, status = os.waitpid(self.pid, os.WNOHANG)
            if pid:
                os.close(self.fd)
                return os.waitstatus_to_exitcode(status)
            assert time.monotonic() < deadline, self.output
