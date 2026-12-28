from terminal_games.shp.puzzle import Part, Puzzle

TITLE = "Pass it on"
NEW = ["export"]
USES = ["cat", "./"]


def build(world):
    rng = world.rng
    key, value, other = world.words(3)
    name = key.upper()
    number = rng.randint(1000, 9999)
    script = (
        "#!/bin/bash\n"
        f'if [ "${name}" != "{value}" ]; then\n'
        f'    echo "{name} is not set to the right word"\n'
        "    exit 1\n"
        "fi\n"
        f'echo "started {number}" > "$HOME/start.txt"\n'
    )
    world.file("tools/start.sh", script, 0o755)
    world.file("settings.txt", f"{other}: {world.words(1)[0]}\n{key}: {value}\n")
    return Puzzle(
        intro=f"tools/start.sh needs a variable called {name}. "
        "Its value is in settings.txt.",
        parts=[
            Part(
                "Get start.sh to write start.txt.",
                lambda now: world.has("start.txt", f"started {number}\n"),
            ),
            Part(
                "Do not change tools/start.sh.",
                lambda now: world.has("tools/start.sh", script),
            ),
        ],
        solution=f"export {name}={value}; ./tools/start.sh",
        wrong=[
            f"{name}={value}; ./tools/start.sh",
            "sed -i 's/!=/=/' tools/start.sh; ./tools/start.sh",
        ],
    )
