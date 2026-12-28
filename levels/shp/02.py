from terminal_games.shp.puzzle import Part, Puzzle

TITLE = "Look around"
NEW = ["ls", "cd"]
USES = ["cp"]


def build(world):
    world.folder("inbox")
    texts = {}
    for folder in world.tree("storage", 3, 3)[-9:]:
        for word in world.words(2):
            texts[f"{folder}/{word}.txt"] = world.text()
    for path, text in texts.items():
        world.file(path, text)
    source = world.rng.choice(list(texts))
    folder, key = source.rsplit("/", 1)
    text = texts[source]
    return Puzzle(
        intro=f"Somewhere under storage is {key}.",
        parts=[
            Part(
                "Copy it into inbox.",
                lambda now: world.has(f"inbox/{key}", text) and world.has(source, text),
            ),
            Part(
                "End up in the folder where you found it.",
                lambda now: now.cwd == folder,
            ),
        ],
        solution=f"cp {source} inbox/; cd {folder}",
        wrong=[
            f"cp {source} inbox/",
            f"mv {source} inbox/; cd {folder}",
        ],
    )
