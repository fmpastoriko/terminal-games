from terminal_games.shp.puzzle import Part, Puzzle

TITLE = "Search and save"
NEW = ["grep", "wc", ">"]
USES = ["ls", "cd"]


def build(world):
    rng = world.rng
    folder, *others = world.words(3)
    for other in others:
        world.file(f"shop/{other}/{world.words(1)[0]}.txt", world.text())
    count = rng.randint(300, 400)
    kinds = ["REFUND"] * rng.randint(15, 30) + ["refund"] * rng.randint(3, 6)
    kinds += ["paid"] * (count - len(kinds))
    rng.shuffle(kinds)
    lines = [
        "customer asked about refund policy\n"
        if kind == "refund"
        else f"order {number} {kind} {rng.randrange(10, 500, 5)}\n"
        for number, kind in enumerate(kinds, rng.randint(10_000, 90_000))
    ]
    log = f"shop/{folder}/orders.log"
    world.file(log, "".join(lines))
    refunds = "".join(line for line in lines if "REFUND" in line)
    return Puzzle(
        intro="Somewhere under shop is orders.log.",
        parts=[
            Part(
                "Save every line that contains REFUND, in capitals, "
                "to refunds.txt in your home folder.",
                lambda now: world.has("refunds.txt", refunds),
            ),
            Part(
                "Answer with the number of lines in orders.log.",
                lambda now: now.answer == str(count),
            ),
        ],
        solution=f'grep REFUND {log} > refunds.txt; answer "$(wc -l < {log})"',
        wrong=[
            f'grep -i REFUND {log} > refunds.txt; answer "$(wc -l < {log})"',
            f'grep REFUND {log} > refunds.txt; answer "$(wc -l < refunds.txt)"',
        ],
        answer=str(count),
    )
