import os
from shlex import quote

from terminal_games.shp.puzzle import Part, Puzzle

TITLE = "Keep one"
NEW = ["cat", "rm"]
USES = ["ls -a", "cd"]


def build(world):
    a, b, c, d, e, f, g = world.words(7)
    dashed = f"-{e}.txt"
    hidden = f".{f}.txt"
    names = [f"{a}.txt", f"{b}.txt", f"{c} {d}.txt", dashed, hidden, f"{g}.txt"]
    keep = world.rng.choice(names)
    texts = {}
    for name in names:
        lines = world.text(world.rng.randint(2, 3)).splitlines()
        if name == keep:
            lines[world.rng.randrange(len(lines))] = "KEEP"
        texts[name] = "\n".join(lines) + "\n"
        world.file(f"notes/{name}", texts[name])

    def remove(*kept):
        doomed = " ".join(quote(name) for name in names if name not in kept)
        return f"cd notes; rm -- {doomed}"

    return Puzzle(
        intro="One file in notes contains the word KEEP.",
        parts=[
            Part(
                "Delete every other file in notes.",
                lambda now: os.listdir(world.path("notes")) == [keep],
            ),
            Part(
                "Do not change the file you keep.",
                lambda now: world.has(f"notes/{keep}", texts[keep]),
            ),
        ],
        solution=remove(keep),
        wrong=[remove(), remove(keep, dashed if keep == hidden else hidden)],
    )
