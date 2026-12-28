from terminal_games.shp.puzzle import Part, Puzzle
from terminal_games.shp.world import pack

TITLE = "The failed logins"
NEW = []
USES = ["tar", "mkdir", "grep -r", "cut", "sort", "uniq", "|", ">", "wc", "ln -s"]


def build(world):
    rng = world.rng
    users = world.words(12)
    failing = users[:7]
    days = sorted(rng.sample(range(10, 29), 6))
    files, failed = {}, 0
    for day in days:
        lines = [f"login ok user={rng.choice(users)}" for _ in range(15)]
        lines += [f"login failed later user={users[-1]}"] * 2
        names = [*failing, *rng.choices(failing, k=rng.randint(2, 6))]
        lines += [f"login FAILED user={name}" for name in names]
        failed += len(names)
        rng.shuffle(lines)
        files[f"logs/2026-04-{day}.log"] = "\n".join(lines) + "\n"
    world.file("export.tar.gz", pack(files))
    expected = "".join(f"{name}\n" for name in sorted(failing))
    newest = f"case/logs/2026-04-{days[-1]}.log"

    def script(grep, unique):
        return (
            "mkdir case; tar -xzf export.tar.gz -C case; "
            f"{grep} FAILED case/logs | cut -d = -f 2 | sort{unique} > users.txt; "
            f"ln -s {newest} latest; answer {failed}"
        )

    return Puzzle(
        parts=[
            Part(
                "Make a folder called case and unpack export.tar.gz into it.",
                lambda now: all(
                    world.has(f"case/{path}", text) for path, text in files.items()
                ),
            ),
            Part(
                "Save every user with a line that says FAILED, in capitals, "
                "to users.txt, in alphabetical order, each name once.",
                lambda now: world.has("users.txt", expected),
            ),
            Part(
                "Answer with the number of lines that say FAILED in all logs.",
                lambda now: now.answer == str(failed),
            ),
            Part(
                "Make a link called latest in your home folder "
                "that points to the log of the last day.",
                lambda now: world.points_to("latest") == newest,
            ),
        ],
        solution=script("grep -rh", " | uniq"),
        wrong=[script("grep -rhi", " | uniq"), script("grep -rh", "")],
        answer=str(failed),
    )
