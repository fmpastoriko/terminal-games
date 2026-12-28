from terminal_games.shp.puzzle import Part, Puzzle

TITLE = "Copy and move"
NEW = ["cp", "mv"]
USES = []


def build(world):
    names = [f"{word}.txt" for word in world.words(3)]
    texts = {name: world.text() for name in names}
    for name, text in texts.items():
        world.file(name, text)
    world.folder("backup")
    world.folder("done")
    a, b, c = names
    return Puzzle(
        parts=[
            Part(
                f"Copy {a} into backup.",
                lambda now: (
                    world.has(f"backup/{a}", texts[a]) and world.has(a, texts[a])
                ),
            ),
            Part(
                f"Move {b} into done.",
                lambda now: world.has(f"done/{b}", texts[b]) and world.gone(b),
            ),
            Part(f"Leave {c} where it is.", lambda now: world.has(c, texts[c])),
        ],
        solution=f"cp {a} backup/; mv {b} done/",
        wrong=[
            f"mv {a} backup/; mv {b} done/",
            f"cp {a} backup/; cp {b} done/",
        ],
    )
