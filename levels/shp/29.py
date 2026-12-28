from terminal_games.shp.puzzle import Part, Puzzle

TITLE = "Open doors"
NEW = ["find -perm"]
USES = ["find", "ls -l", "chmod", "xargs", "sort"]


def build(world):
    rng = world.rng
    top = world.words(1)[0]
    folders = world.tree(top, 3, 2)
    modes = [0o666, 0o646, 0o606, 0o777, 0o666]
    modes += [0o644, 0o664, 0o640, 0o600, 0o755, 0o775, 0o660] * 3
    names = [f"{rng.choice(folders)}/{word}.txt" for word in world.words(len(modes))]
    files = dict(zip(names, modes, strict=True))
    for name, mode in files.items():
        world.file(name, world.text(), mode)
    opened = sorted(name for name, mode in files.items() if mode & 0o002)

    def listed():
        lines = world.path("open.txt").read_text().splitlines()
        return [line.removeprefix("./") for line in lines]

    def script(perm, change):
        return (
            f"find {top} -type f -perm {perm} | sort > open.txt; "
            f"xargs chmod {change} < open.txt"
        )

    return Puzzle(
        intro=f"Some files under {top} can be changed by everyone, "
        "because others have write permission.",
        parts=[
            Part(
                "Save the paths of those files to open.txt, in alphabetical order.",
                lambda now: listed() == opened,
            ),
            Part(
                "Take the write permission away from others on those files. "
                "Change no other permission.",
                lambda now: all(
                    world.mode(name) == mode & ~0o002 for name, mode in files.items()
                ),
            ),
        ],
        solution=script("-o=w", "o-w"),
        wrong=[script("-o=w", "644"), script("666", "o-w")],
    )
