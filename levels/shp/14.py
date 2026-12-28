from terminal_games.shp.puzzle import Part, Puzzle

TITLE = "Change the text"
NEW = ["sed"]
USES = ["cat", "grep"]


def build(world):
    rng = world.rng
    old, new, user, *keys = world.words(9)
    lines = [
        f"{keys[0]} = {old}",
        f"{keys[1]} = {rng.randint(10, 99)}",
        f"{keys[2]} = {old}/data:{old}/logs",
        f"color = #{rng.randrange(16**6):06x}",
        f"{keys[3]} = {user}@{old}",
        f"{keys[4]} = {old.upper()}",
        f"{keys[5]} = {rng.randint(1000, 9999)}",
    ]
    rng.shuffle(lines)
    noisy = list(lines)
    for _ in range(3):
        noisy.insert(rng.randrange(len(noisy) + 1), f"# {world.text().strip()}")
    world.file("app.conf", "\n".join(noisy) + "\n")
    expected = "\n".join(lines).replace(old, new) + "\n"

    def rows():
        return world.path("app.conf").read_text().splitlines()

    def settings():
        return "\n".join(row for row in rows() if not row.startswith("#"))

    swap = f"sed -i 's/{old}/{new}/g' app.conf"
    return Puzzle(
        parts=[
            Part(
                f"Replace every {old} in app.conf with {new}. "
                "Capital letters are a different word.",
                lambda now: old not in settings() and settings().count(new) == 4,
            ),
            Part(
                "Delete the lines in app.conf that start with # .",
                lambda now: (
                    len(rows()) > 0 and not any(row.startswith("#") for row in rows())
                ),
            ),
            Part(
                "Leave everything else in app.conf as it is.",
                lambda now: world.has("app.conf", expected),
            ),
        ],
        solution=f"{swap}; sed -i '/^#/d' app.conf",
        wrong=[
            f"sed -i 's/{old}/{new}/' app.conf; sed -i '/^#/d' app.conf",
            f"{swap}; sed -i '/#/d' app.conf",
        ],
    )
