from terminal_games.shp.puzzle import Part, Puzzle
from terminal_games.shp.world import pack

TITLE = "Pack and unpack"
NEW = ["tar"]
USES = ["mkdir", "ls", "rm"]


def build(world):
    rng = world.rng
    docs, photos, *words = world.words(14)
    inside = {f"{docs}/{word}.txt": world.text(3) for word in words[:5]}
    loose = {
        f"{photos}/{word}.txt": world.text(rng.randint(2, 9)) for word in words[5:]
    }
    world.file("backup.tar.gz", pack(inside))
    for path, text in loose.items():
        world.file(path, text)
    wanted = {path: text.encode() for path, text in loose.items()}
    unpack = "mkdir restored; tar -xzf backup.tar.gz -C restored"
    return Puzzle(
        parts=[
            Part(
                "Make a folder called restored and unpack backup.tar.gz into it.",
                lambda now: all(
                    world.has(f"restored/{path}", text) for path, text in inside.items()
                ),
            ),
            Part(
                f"Pack the folder {photos} into {photos}.tar.gz.",
                lambda now: world.archive(f"{photos}.tar.gz") == wanted,
            ),
            Part(
                f"Delete the folder {photos}.",
                lambda now: world.gone(photos),
            ),
        ],
        solution=f"{unpack}; tar -czf {photos}.tar.gz {photos}; rm -r {photos}",
        wrong=[
            f"tar -xzf backup.tar.gz; tar -czf {photos}.tar.gz {photos}; rm -r {photos}",
            f"{unpack}; tar -czf {photos}.tar.gz {photos}",
        ],
    )
