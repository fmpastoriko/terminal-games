from terminal_games.shp.puzzle import Part, Puzzle

TITLE = "What changed"
NEW = ["diff", "comm"]
USES = ["sort", "mkdir", "cp", ">"]


def build(world):
    rng = world.rng
    names = [f"{word}.txt" for word in world.words(14)]
    changed = rng.choice(names)
    before = {name: world.text(rng.randint(8, 20)) for name in names}
    lines = before[changed].splitlines()
    lines[rng.randrange(len(lines))] = world.text().strip()
    after = before | {changed: "\n".join(lines) + "\n"}
    for name in names:
        world.file(f"old/{name}", before[name])
        world.file(f"new/{name}", after[name])
    people = world.words(40)
    added = people[:6]
    monday, tuesday = people[6:], people[:30]
    for day, list_ in (("monday", monday), ("tuesday", tuesday)):
        world.file(f"{day}.txt", "\n".join(rng.sample(list_, len(list_))) + "\n")
    expected = "".join(f"{person}\n" for person in sorted(added))

    def script(folder, columns):
        return (
            f"mkdir changed; cp {folder}/{changed} changed/; "
            f"comm {columns} <(sort monday.txt) <(sort tuesday.txt) > added.txt"
        )

    return Puzzle(
        intro="old and new hold files with the same names, "
        "and one of them has changed.",
        parts=[
            Part(
                "Make a folder called changed and copy the changed file "
                "from new into it.",
                lambda now: world.has(f"changed/{changed}", after[changed]),
            ),
            Part(
                "Save the words that are in tuesday.txt but not in monday.txt "
                "to added.txt, in alphabetical order.",
                lambda now: world.has("added.txt", expected),
            ),
        ],
        solution=script("new", "-13"),
        wrong=[script("old", "-13"), script("new", "-23")],
    )
