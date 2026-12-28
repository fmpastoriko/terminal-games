from terminal_games.shp.puzzle import Part, Puzzle

TITLE = "Pointing somewhere else"
NEW = ["ln -s"]
USES = ["ls -l", "cd", "rm"]


def build(world):
    rng = world.rng
    app = world.words(1)[0]
    major = rng.randint(1, 8)
    versions = [f"{app}-{major}.{minor}" for minor in (2, 9, 10, rng.randint(11, 19))]
    newest = versions[-1]
    for version in versions:
        world.file(f"releases/{version}/readme.txt", world.text())
    good = {word: f"../releases/{rng.choice(versions)}" for word in world.words(5)}
    broken, missing = world.words(2)
    for name, target in {**good, broken: f"../releases/{missing}"}.items():
        world.link(f"links/{name}", target)

    def kept():
        return all(
            world.points_to(f"links/{name}") == target.removeprefix("../")
            for name, target in good.items()
        )

    make = f"ln -s releases/{newest} current"
    return Puzzle(
        intro="releases has one folder for each version. "
        f"{versions[2]} is newer than {versions[1]}.",
        parts=[
            Part(
                "Make a link called current in your home folder "
                "that points to the folder of the newest version.",
                lambda now: world.points_to("current") == f"releases/{newest}",
            ),
            Part(
                "Delete the link in links that points to nothing. Keep the others.",
                lambda now: world.gone(f"links/{broken}") and kept(),
            ),
        ],
        solution=f"{make}; rm links/{broken}",
        wrong=[
            f"ln -s releases/{versions[1]} current; rm links/{broken}",
            f"{make}; rm links/{next(iter(good))}",
        ],
    )
