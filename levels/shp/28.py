import hashlib

from terminal_games.shp.puzzle import Part, Puzzle

TITLE = "Trust, but check"
NEW = ["sha256sum"]
USES = ["cat", "mkdir", "mv", "diff"]


def build(world):
    rng = world.rng
    names = [f"downloads/{word}.txt" for word in world.words(9)]
    texts = {name: world.text(rng.randint(10, 30)) for name in names}
    changed = rng.choice(names)
    own = f"{world.words(1)[0]}.txt"
    texts[own] = world.text(4)

    def line(name):
        return f"{hashlib.sha256(texts[name].encode()).hexdigest()}  {name}\n"

    world.file("sums.txt", "".join(line(name) for name in names))
    right = line(own)
    texts[changed] = texts[changed].replace(" ", "  ", 1)
    for name, text in texts.items():
        world.file(name, text)
    others = [name for name in names if name != changed]
    file = changed.split("/")[1]
    return Puzzle(
        intro="sums.txt has the right checksum of every file in downloads. "
        "One of the files was changed later.",
        parts=[
            Part(
                "Make a folder called bad and move the changed file into it.",
                lambda now: (
                    world.has(f"bad/{file}", texts[changed])
                    and world.gone(changed)
                    and all(world.has(name, texts[name]) for name in others)
                ),
            ),
            Part(
                f"Save the checksum of {own} to own.txt.",
                lambda now: (
                    world.path("own.txt").read_text().split()[:1] == right.split()[:1]
                ),
            ),
        ],
        solution=f"mkdir bad; mv {changed} bad/; sha256sum {own} > own.txt",
        wrong=[
            f"mkdir bad; mv {others[0]} bad/; sha256sum {own} > own.txt",
            f"mkdir bad; mv {changed} bad/; md5sum {own} > own.txt",
        ],
    )
