from terminal_games.shp.puzzle import Part, Puzzle

TITLE = "Make it run"
NEW = ["chmod", "ls -l", "./"]
USES = ["cat", "mkdir", "rm"]
SCRIPT = (
    "#!/bin/bash\n"
    'if [ ! -d "$HOME/{out}" ]; then\n'
    '    echo "folder missing"\n'
    "    exit 1\n"
    "fi\n"
    'echo "report {number}" > "$HOME/{out}/report.txt"\n'
)


def build(world):
    out = world.words(1)[0]
    number = world.rng.randint(1000, 9999)
    script = SCRIPT.format(out=out, number=number)
    world.file("tools/report.sh", script)
    world.file("tools/old.sh", f"#!/bin/bash\necho {world.words(1)[0]}\n")
    return Puzzle(
        intro="tools/report.sh only works when a certain folder "
        "exists in your home folder.",
        parts=[
            Part(
                "Let only the owner read, write and run report.sh.",
                lambda now: (
                    world.mode("tools/report.sh") == 0o700
                    and world.has("tools/report.sh", script)
                ),
            ),
            Part(
                "Get report.sh to write its report.",
                lambda now: world.has(f"{out}/report.txt", f"report {number}\n"),
            ),
            Part("Delete tools/old.sh.", lambda now: world.gone("tools/old.sh")),
        ],
        solution=(
            f"mkdir {out}; chmod 700 tools/report.sh; "
            "./tools/report.sh; rm tools/old.sh"
        ),
        wrong=[
            (
                f"mkdir {out}; chmod 755 tools/report.sh; "
                "./tools/report.sh; rm tools/old.sh"
            ),
            "chmod 700 tools/report.sh; rm tools/old.sh",
        ],
    )
