from terminal_games.shp.puzzle import Part, Puzzle

TITLE = "Search every folder"
NEW = ["grep -r"]
USES = ["mkdir", "cp", "grep"]


def build(world):
    rng = world.rng
    folders = world.tree("site", 3, 3)
    names = [f"{word}.html" for word in world.words(24)]
    secret, *others = world.words(5)
    texts = {name: world.text(rng.randint(3, 8)) for name in names}
    page, *decoys = names[:5]
    texts[page] = f"{world.text(2)}token={secret}\n{world.text()}"
    for name, other in zip(decoys, others, strict=True):
        texts[name] += f"old token={other}\n"
    for name, text in texts.items():
        world.file(f"{rng.choice(folders)}/{name}", text)

    def files():
        return sorted(path.name for path in world.path("found").iterdir())

    return Puzzle(
        intro="One file under site has a line that starts with token= .",
        parts=[
            Part(
                "Make a folder called found and copy only that file into it.",
                lambda now: (
                    files() == [page] and world.has(f"found/{page}", texts[page])
                ),
            ),
            Part(
                "Answer with the word after token= on that line.",
                lambda now: now.answer == secret,
            ),
        ],
        solution=(
            'mkdir found; cp "$(grep -rl ^token= site)" found/; '
            'answer "$(grep -rh ^token= site | cut -d = -f 2)"'
        ),
        wrong=[
            f"mkdir found; cp $(grep -rl token= site) found/; answer {secret}",
            f'mkdir found; cp "$(grep -rl ^token= site)" found/; answer {others[0]}',
        ],
        answer=secret,
    )
