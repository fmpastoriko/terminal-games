from terminal_games.shp.puzzle import Part, Puzzle

TITLE = "Many at once"
NEW = ["xargs"]
USES = ["cat", "ls", "rm"]


def build(world):
    rng = world.rng
    folder = world.words(1)[0]
    words = world.words(64)
    names = [f"{word}.tmp" for word in words[:40]]
    names += [f"{a} {b}.tmp" for a, b in zip(words[40:52], words[52:], strict=True)]
    rng.shuffle(names)
    doomed = names[:34] + [name for name in names[34:] if " " in name][:2]
    kept = {name: world.text() for name in names if name not in doomed}
    for name in names:
        world.file(f"{folder}/{name}", kept.get(name, world.text()))
    world.file("list.txt", "".join(f"{folder}/{name}\n" for name in doomed))

    def left():
        return sorted(path.name for path in world.path(folder).iterdir())

    return Puzzle(
        intro=f"list.txt has the paths of {len(doomed)} files in {folder}, one per line. "
        "Some names have a space.",
        parts=[
            Part(
                "Delete every file that list.txt names.",
                lambda now: not set(doomed) & set(left()),
            ),
            Part(
                f"Keep every other file in {folder}.",
                lambda now: set(kept) <= set(left()),
            ),
        ],
        solution="xargs -d '\\n' rm < list.txt",
        wrong=["xargs rm < list.txt 2> /dev/null", f"rm {folder}/*"],
    )
