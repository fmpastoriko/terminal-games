from terminal_games.shp.puzzle import Part, Puzzle

TITLE = "The big one"
NEW = ["find"]
USES = ["tail", "mkdir", "mv"]


def build(world):
    rng = world.rng
    folders = world.tree("archive", 3, 2, 2)
    big, *small = [f"{word}.txt" for word in world.words(41)]
    texts = {
        f"{rng.choice(folders)}/{name}": world.text(rng.randint(5, 60))
        for name in small
    }
    last = world.words(1)[0]
    size = rng.randint(12_500, 19_500)
    text = ""
    while len(text) < size:
        text += world.text()
    text += f"{last}\n"
    source = f"{rng.choice(folders[1:])}/{big}"
    world.file(source, text)
    for path, content in texts.items():
        world.file(path, content)
    find = "find archive -size +10k -exec {} {{}} big/ \\;"
    return Puzzle(
        intro="One file under archive is larger than 10 kilobytes.",
        parts=[
            Part(
                "Make a folder called big and move that file into it.",
                lambda now: (
                    world.has(f"big/{big}", text)
                    and world.gone(source)
                    and all(world.has(path, content) for path, content in texts.items())
                ),
            ),
            Part(
                "Answer with the last line of that file.",
                lambda now: now.answer == last,
            ),
        ],
        solution=f'mkdir big; {find.format("mv")}; answer "$(tail -n 1 big/*)"',
        wrong=[
            f'mkdir big; {find.format("cp")}; answer "$(tail -n 1 big/*)"',
            f'mkdir big; {find.format("mv")}; answer "$(head -n 1 big/*)"',
        ],
        answer=last,
    )
