import base64

from terminal_games.shp.puzzle import Part, Puzzle
from terminal_games.shp.world import pack

TITLE = "The last case"
NEW = []
USES = ["tar", "awk", "sort", "comm", "base64", "export", "./", "2>", "sed"]


def build(world):
    rng = world.rng
    code, chief, *words = world.words(40)
    people = words[:24]
    known, seen = people[5:], people[:19]
    new = "".join(f"{name}\n" for name in sorted(people[:5]))
    rows = [
        (rng.choice(seen), rng.choice([200, 200, 403, 404]), rng.randint(100, 9000))
        for _ in range(120)
    ]
    rows += [(name, 200, 403) for name in seen]
    rng.shuffle(rows)
    total = sum(size for _, status, size in rows if status == 403)
    good = "".join(f"found {word}\n" for word in words[24:30])
    bad = "".join(f"lost {word}\n" for word in words[30:35])
    report = f"case of {chief}\n{good}signed by {chief}, {chief}\n"
    script = (
        "#!/bin/bash\n"
        f'if [ "$CODE" != "{code}" ]; then\n'
        '    echo "CODE is wrong"\n'
        "    exit 1\n"
        "fi\n"
        f"printf '%s' '{bad}' >&2\n"
        f"printf '%s' '{report}'\n"
    )
    files = {
        "access.txt": "".join(f"{a} {b} {c}\n" for a, b, c in rows),
        "known.txt": "".join(f"{name}\n" for name in rng.sample(known, len(known))),
        "seen.txt": "".join(f"{name}\n" for name in rng.sample(seen, len(seen))),
        "code.txt": base64.b64encode(f"{code}\n".encode()).decode() + "\n",
        "report.sh": script,
    }
    world.file("evidence.tar.gz", pack(files, 0o755))

    def play(match, change):
        return (
            "mkdir case; tar -xzf evidence.tar.gz -C case; cd case; "
            f"comm -13 <(sort known.txt) <(sort seen.txt) > new.txt; "
            'export CODE="$(base64 -d code.txt)"; '
            "./report.sh > report.txt 2> errors.txt; "
            f"sed -i 's/{chief}/HIDDEN/{change}' report.txt; "
            f"answer \"$(awk '{match} {{ s += $3 }} END {{ print s }}' access.txt)\""
        )

    return Puzzle(
        parts=[
            Part(
                "Make a folder called case and unpack evidence.tar.gz into it.",
                lambda now: all(
                    world.has(f"case/{path}", text) for path, text in files.items()
                ),
            ),
            Part(
                "access.txt has a name, a status and a size. Answer with the sum "
                "of the sizes of all lines with status 403.",
                lambda now: now.answer == str(total),
            ),
            Part(
                "Save the names that are in seen.txt but not in known.txt "
                "to case/new.txt, in alphabetical order.",
                lambda now: world.has("case/new.txt", new),
            ),
            Part(
                "report.sh needs a variable called CODE. Its value is in code.txt, "
                "in base64. Run report.sh and save its errors to case/errors.txt.",
                lambda now: world.has("case/errors.txt", bad),
            ),
            Part(
                "Save its normal output to case/report.txt, "
                f"with HIDDEN in place of every {chief}.",
                lambda now: world.has(
                    "case/report.txt", report.replace(chief, "HIDDEN")
                ),
            ),
        ],
        solution=play("$2 == 403", "g"),
        wrong=[play("/403/", "g"), play("$2 == 403", "")],
        answer=str(total),
    )
