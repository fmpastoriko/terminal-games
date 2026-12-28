import json
import os
import socket
import sys

SOCKET = "/run/game/run/game.sock"


def current_folder() -> str | None:
    try:
        return os.getcwd()
    except OSError:
        return None


def ask(action: str, args: list[str]) -> str:
    request = {"action": action, "args": args, "cwd": current_folder()}
    with socket.socket(socket.AF_UNIX) as connection:
        connection.settimeout(10)
        connection.connect(SOCKET)
        connection.sendall(json.dumps(request).encode() + b"\n")
        return connection.makefile(encoding="utf-8").read()


def main() -> None:
    action, *args = sys.argv[1:]
    try:
        reply = ask(action, args)
    except OSError:
        reply = "The game is not running." if action == "check" else ""
    if reply:
        print(reply)


main()
