from terminal_games.shp.puzzle import Part, Puzzle

TITLE = "Add it up"
NEW = ["awk"]
USES = ["cat", ">"]


def build(world):
    rng = world.rng
    file = world.words(1)[0]
    count = rng.randint(60, 90)
    amounts = [500, 500, *(rng.randint(20, 499) for _ in range(count - 14))]
    amounts += [rng.randint(501, 900) for _ in range(12)]
    rng.shuffle(amounts)
    kinds = rng.choices(["paid", "unpaid", "refunded"], weights=[5, 2, 1], k=count)
    first = rng.randint(1000, 8000)
    rows = list(zip(range(first, first + count), kinds, amounts, strict=True))
    world.file(
        f"{file}.txt",
        "".join(f"{a}{' ' * rng.randint(1, 4)}{b:<9} {c}\n" for a, b, c in rows),
    )
    total = sum(amount for _, kind, amount in rows if kind == "paid")
    big = "".join(f"{number}\n" for number, _, amount in rows if amount > 500)

    def script(paid, limit):
        return (
            f"answer \"$(awk '{paid}{{ s += $3 }} END {{ print s }}' {file}.txt)\"; "
            f"awk '$3 {limit} {{ print $1 }}' {file}.txt > big.txt"
        )

    return Puzzle(
        intro=f"{file}.txt has three columns: order number, status and amount.",
        parts=[
            Part(
                "Answer with the sum of the amounts of all orders "
                "with the status paid.",
                lambda now: now.answer == str(total),
            ),
            Part(
                "Save the numbers of all orders with an amount above 500 "
                "to big.txt, in the order of the file.",
                lambda now: world.has("big.txt", big),
            ),
        ],
        solution=script('$2 == "paid" ', "> 500"),
        wrong=[script("/paid/ ", "> 500"), script('$2 == "paid" ', ">= 500")],
        answer=str(total),
    )
