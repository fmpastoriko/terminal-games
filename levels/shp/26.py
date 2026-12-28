from terminal_games.shp.puzzle import Part, Puzzle

TITLE = "Out of space"
NEW = ["du"]
USES = ["ls -l", "sort", "rm"]


def build(world):
    rng = world.rng
    big, single, many, *rest = world.words(6)
    sizes = {
        big: [rng.randint(200, 230), rng.randint(140, 180), rng.randint(130, 180)],
        single: [rng.randint(260, 300)],
        many: [rng.randint(4, 8) for _ in range(12)],
        **{name: [rng.randint(10, 40), rng.randint(10, 40)] for name in rest},
    }
    files = {}
    for folder in rng.sample(list(sizes), len(sizes)):
        for size in sizes[folder]:
            name = f"media/{folder}/{world.words(1)[0]}.raw"
            files[name] = (world.text(20) * size)[: size * 1000]
            world.file(name, files[name])

    def largest(folder):
        inside = [name for name in files if name.startswith(f"media/{folder}/")]
        return max(inside, key=lambda name: len(files[name]))

    doomed = largest(big)
    return Puzzle(
        parts=[
            Part(
                "Answer with the name of the folder in media that uses the most space.",
                lambda now: now.answer == big,
            ),
            Part(
                "Delete the largest file in that folder and nothing else.",
                lambda now: (
                    world.gone(doomed)
                    and all(world.path(n).is_file() for n in files if n != doomed)
                ),
            ),
        ],
        solution=f"answer {big}; rm {doomed}",
        wrong=[f"answer {many}; rm {doomed}", f"answer {big}; rm {largest(single)}"],
        answer=big,
    )
