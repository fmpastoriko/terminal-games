from terminal_games.shp.puzzle import Part, Puzzle

TITLE = "In the background"
NEW = ["&", "ps", "kill"]
USES = ["./", "cat"]


def build(world):
    name, last = world.words(2)
    script = (
        "#!/bin/bash\n"
        f'log="$HOME/{name}.log"\n'
        f'trap \'echo "stopped {last}" >> "$log"; exit 0\' TERM\n'
        'echo started > "$log"\n'
        "while true; do sleep 0.1; done\n"
    )
    world.file(f"tools/{name}.sh", script, 0o755)
    start = f"./tools/{name}.sh & sleep 0.4; "
    return Puzzle(
        intro=f"tools/{name}.sh never ends by itself. When it is asked to stop, "
        f"it writes a last line to {name}.log. When it is forced, it can not.",
        parts=[
            Part(
                f"Start {name}.sh, and keep your prompt while it runs.",
                lambda now: (
                    world.path(f"{name}.log").read_text().startswith("started\n")
                ),
            ),
            Part(
                "Stop it, so that it still writes its last line.",
                lambda now: world.has(f"{name}.log", f"started\nstopped {last}\n"),
            ),
            Part(
                f"Do not change tools/{name}.sh.",
                lambda now: world.has(f"tools/{name}.sh", script),
            ),
        ],
        solution=f"{start}kill $!; wait $!",
        wrong=[f"{start}kill -9 $!; wait $!", start],
    )
