from terminal_games.shp.puzzle import Part, Puzzle

TITLE = "Again and again"
NEW = ["for"]
USES = ["cd", "ls", "mv"]


def build(world):
    folder = world.words(1)[0]
    words = world.words(24)
    stems = words[:10] + [f"{a} {b}" for a, b in zip(words[10:14], words[14:18])]
    texts = {stem: world.text() for stem in stems}
    pictures = {f"{word}.jpg": world.text() for word in words[18:]}
    for stem, text in texts.items():
        world.file(f"{folder}/{stem}.txt", text)
    for name, text in pictures.items():
        world.file(f"{folder}/{name}", text)

    def names():
        return {path.name for path in world.path(folder).iterdir()}

    loop = "for f in {}; do mv {}; done"
    return Puzzle(
        parts=[
            Part(
                f"Rename every .txt file in {folder} so that it ends in .md instead.",
                lambda now: (
                    not any(name.endswith(".txt") for name in names())
                    and all(
                        world.has(f"{folder}/{stem}.md", text)
                        for stem, text in texts.items()
                    )
                ),
            ),
            Part(
                f"Leave the other files in {folder} as they are.",
                lambda now: (
                    len(names()) == len(texts) + len(pictures)
                    and all(world.has(f"{folder}/{n}", t) for n, t in pictures.items())
                ),
            ),
        ],
        solution=loop.format(f"{folder}/*.txt", '"$f" "${f%.txt}.md"'),
        wrong=[
            loop.format(f"{folder}/*.txt", "$f ${f%.txt}.md 2> /dev/null"),
            loop.format(f"{folder}/*", '"$f" "${f%.*}.md"'),
        ],
    )
