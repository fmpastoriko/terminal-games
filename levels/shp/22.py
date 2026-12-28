from terminal_games.shp.puzzle import Part, Puzzle

TITLE = "Which ones failed?"
NEW = ["||"]
USES = ["for", "./", "echo", ">>"]


def build(world):
    rng = world.rng
    folder = world.words(1)[0]
    names = [f"{word}.sh" for word in world.words(16)]
    failing = rng.sample(names, 5)
    for name in names:
        says = rng.choice(["finished", "error: nothing to do", "finished with errors"])
        code = rng.randint(1, 4) if name in failing else 0
        world.file(
            f"{folder}/{name}", f"#!/bin/bash\necho '{says}'\nexit {code}\n", 0o755
        )
    expected = sorted(failing)

    def found():
        text = world.path("failed.txt").read_text()
        return sorted(line.rsplit("/", 1)[-1] for line in text.splitlines())

    loop = f"for f in {folder}/*.sh; do {{}}; done"
    return Puzzle(
        intro=f"Every script in {folder} ends with an exit code. "
        "0 means it worked. What a script prints says nothing about that.",
        parts=[
            Part(
                f"Run every script in {folder} and save the names of the ones "
                "that failed to failed.txt, one per line.",
                lambda now: found() == expected,
            ),
        ],
        solution=loop.format('./"$f" || echo "$f" >> failed.txt'),
        wrong=[
            loop.format('./"$f" && echo "$f" >> failed.txt'),
            loop.format('./"$f" | grep -q error && echo "$f" >> failed.txt'),
        ],
    )
