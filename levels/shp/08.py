from terminal_games.shp.puzzle import Part, Puzzle

TITLE = "Count the names"
NEW = ["sort", "uniq", "|"]
USES = ["head", ">"]
NAMES = (
    "adam alice anna ben carl clara david diana edith emma felix fiona george grace "
    "hannah henry irene jack julia karl laura leo lucy maria martin nina noah oliver "
    "olivia oscar paula peter rose ruth sam sarah simon sofia thomas victor "
)


def build(world):
    rng = world.rng
    top, *names = rng.sample(NAMES.split(), 35)
    once, often = names[:12], names[12:]
    lines = once + [top] * 25
    for name in often:
        lines += [name] * rng.randint(8, 15)
    rng.shuffle(lines)
    world.file("visitors.txt", "\n".join(lines) + "\n")
    expected = "\n".join(sorted(once)) + "\n"
    answer = (
        'answer "$(sort visitors.txt | uniq -c | sort -rn | head -n 1'
        " | tr -s ' ' | cut -d ' ' -f 3)\""
    )
    return Puzzle(
        intro="visitors.txt has one name per line, and most names repeat.",
        parts=[
            Part(
                "Save the names that appear only once to once.txt, "
                "in alphabetical order.",
                lambda now: world.has("once.txt", expected),
            ),
            Part(
                "Answer with the name that appears most often.",
                lambda now: now.answer == top,
            ),
        ],
        solution=f"sort visitors.txt | uniq -u > once.txt; {answer}",
        wrong=[
            f"sort -u visitors.txt > once.txt; {answer}",
            f"uniq -u visitors.txt > once.txt; {answer}",
        ],
        answer=top,
    )
