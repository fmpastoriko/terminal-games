from terminal_games.shp.puzzle import Part, Puzzle

TITLE = "Your own script"
NEW = ["$1", "if"]
USES = ["echo", ">", "grep", "chmod"]
TESTER = """#!/bin/bash
cd "$HOME" || exit
for name in samples/*; do
    echo "$name: $(./check.sh "$name" 2> /dev/null)"
done > result.txt
"""


def build(world):
    rng = world.rng
    target, *words = world.words(16)
    word = target.upper()
    names = [f"{name}.txt" for name in words[:8]]
    names += [f"{a} {b}.txt" for a, b in zip(words[8:11], words[11:14], strict=True)]
    names += [f"{word}.txt"]
    yes = {*rng.sample(names[:8], 4), *names[8:10]}
    for name in names:
        lines = world.text(4).replace(target, words[14]).splitlines()
        if name in yes:
            lines[rng.randrange(4)] += f" {word}"
        world.file(f"samples/{name}", "\n".join(lines) + "\n")
    world.file("tools/test.sh", TESTER, 0o755)
    replies = {f"samples/{name}: {'yes' if name in yes else 'no'}" for name in names}

    def script(test):
        body = f"if {test}; then echo yes; else echo no; fi"
        return (
            f"printf '%s\\n' '#!/bin/bash' '{body}' > check.sh; "
            "chmod +x check.sh; ./tools/test.sh"
        )

    return Puzzle(
        intro="tools/test.sh runs your script on every file in samples "
        "and saves the replies to result.txt.",
        parts=[
            Part(
                "Write a script called check.sh in your home folder. It gets the "
                f"name of a file and prints yes if the file contains {word}, "
                "else no.",
                lambda now: world.path("check.sh").stat().st_mode & 0o100 != 0,
            ),
            Part(
                "Run tools/test.sh. Every reply must be right.",
                lambda now: (
                    set(world.path("result.txt").read_text().splitlines()) == replies
                    and world.has("tools/test.sh", TESTER)
                ),
            ),
        ],
        solution=script(f'grep -q {word} "$1"'),
        wrong=[script(f"grep -q {word} $1"), script(f'grep -qi {word} <<< "$1"')],
    )
