import os

from terminal_games.shp.puzzle import Part, Puzzle

TITLE = "First and last"
NEW = ["head", "tail"]
USES = ["ls", "mkdir", "cp"]


def build(world):
    folders = world.words(4)
    files = [f"{word}.txt" for word in world.words(5)]
    texts = {(folder, file): world.text() for folder in folders for file in files}
    for (folder, file), text in texts.items():
        world.file(f"data/{folder}/{file}", text)
    folder, *other_folders = world.rng.sample(folders, len(folders))
    file, *other_files = world.rng.sample(files, len(files))
    others = [f"folder: {name}" for name in other_folders]
    others += [f"file: {name}" for name in other_files]
    log = [f"folder: {folder}", *world.rng.choices(others, k=398), f"file: {file}"]
    world.file("server.log", "\n".join(log) + "\n")
    text = texts[folder, file]
    return Puzzle(
        intro="The first line of server.log names a folder in data. "
        "The last line names a file in that folder.",
        parts=[
            Part("Make a folder called picked.", lambda now: world.is_folder("picked")),
            Part(
                "Copy that file into picked.",
                lambda now: (
                    os.listdir(world.path("picked")) == [file]
                    and world.has(f"picked/{file}", text)
                    and world.has(f"data/{folder}/{file}", text)
                ),
            ),
        ],
        solution=f"mkdir picked; cp data/{folder}/{file} picked/",
        wrong=[
            f"mkdir picked; cp data/{other_folders[0]}/{file} picked/",
            f"mkdir picked; cp data/{folder}/{file} data/{folder}/{other_files[0]} picked/",
        ],
    )
