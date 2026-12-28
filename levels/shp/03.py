from terminal_games.shp.puzzle import Part, Puzzle

TITLE = "Hidden file"
NEW = ["ls -a", "mkdir"]
USES = ["cd", "mv"]


def build(world):
    box, secret = world.words(2)
    text = world.text()
    world.file(f"{box}/.{secret}", text)
    return Puzzle(
        intro=f"The folder {box} looks empty, but it is not.",
        parts=[
            Part("Make a folder called found.", lambda now: world.is_folder("found")),
            Part(
                f"Move the hidden file from {box} into found.",
                lambda now: (
                    world.has(f"found/.{secret}", text)
                    and world.gone(f"{box}/.{secret}")
                ),
            ),
        ],
        solution=f"mkdir found; cd {box}; mv .{secret} ../found/",
        wrong=[
            f"mkdir found; cd {box}; cp .{secret} ../found/",
            "mkdir found",
        ],
    )
