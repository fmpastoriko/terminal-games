from terminal_games.shp.puzzle import Part, Puzzle
from terminal_games.shp.world import WORDS

TITLE = "Everything so far"
NEW = []
USES = ["find", "mkdir", "cp", "grep", "sort", "uniq", "|", ">", "wc", "chmod"]


def build(world):
    rng = world.rng
    folders = world.tree("project", 2, 2, 2)
    name, *others = world.words(30)
    log = f"{name}.log"
    for index, other in enumerate(others):
        ending = "log" if index < 7 else "txt"
        world.file(
            f"{rng.choice(folders)}/{other}.{ending}", world.text(rng.randint(2, 20))
        )
    distinct = rng.randint(10, 16)
    errors = [f"ERROR {word} not found\n" for word in rng.sample(WORDS, distinct)]
    lines = errors + rng.choices(errors, k=20)
    lines += [
        f"INFO {word} loaded\n" for word in rng.choices(WORDS, k=120 - len(lines))
    ]
    rng.shuffle(lines)
    text = "".join(lines)
    source = f"{rng.choice(folders[1:])}/{log}"
    world.file(source, text)
    expected = "".join(sorted(errors))
    count = str(distinct)

    def script(unique, chmod):
        return (
            f"mkdir case; find project -name {log} -exec cp {{}} case/ \\;; "
            f"grep ERROR case/{log} | sort{unique} > case/errors.txt; {chmod}"
            'answer "$(wc -l < case/errors.txt)"'
        )

    read_only = "chmod 444 case/errors.txt; "
    return Puzzle(
        intro=f"Somewhere under project is {log}.",
        parts=[
            Part(
                "Make a folder called case and copy the file into it.",
                lambda now: world.has(f"case/{log}", text) and world.has(source, text),
            ),
            Part(
                "Save its lines that contain ERROR to case/errors.txt, "
                "in alphabetical order, each line once.",
                lambda now: world.has("case/errors.txt", expected),
            ),
            Part(
                "Make case/errors.txt read-only for everyone.",
                lambda now: world.mode("case/errors.txt") == 0o444,
            ),
            Part(
                "Answer with the number of lines in case/errors.txt.",
                lambda now: now.answer == count,
            ),
        ],
        solution=script(" | uniq", read_only),
        wrong=[script("", read_only), script(" | uniq", "")],
        answer=count,
    )
