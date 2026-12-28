from terminal_games.shp.puzzle import Part, Puzzle

TITLE = "Two streams"
NEW = ["2>", ">>", "echo"]
USES = ["./", ">"]


def build(world):
    names = world.words(14)
    note = world.words(1)[0]
    kinds = ["ok"] * 8 + ["denied"] * 6
    world.rng.shuffle(kinds)
    pairs = list(zip(kinds, names, strict=True))
    script = "#!/bin/bash\n" + "".join(
        f'echo "{kind} {name}"{" >&2" if kind == "denied" else ""}\n'
        for kind, name in pairs
    )
    world.file("tools/scan.sh", script, 0o755)
    old = world.text(3)
    world.file("notes.txt", old)
    good, bad = (
        "".join(f"{kind} {name}\n" for kind, name in pairs if kind == wanted)
        for wanted in ("ok", "denied")
    )
    return Puzzle(
        intro="tools/scan.sh prints normal output and errors.",
        parts=[
            Part(
                "Save only its normal output to ok.txt.",
                lambda now: world.has("ok.txt", good),
            ),
            Part(
                "Save only its errors to errors.txt.",
                lambda now: world.has("errors.txt", bad),
            ),
            Part(
                f"Add the line {note} to the end of notes.txt.",
                lambda now: world.has("notes.txt", f"{old}{note}\n"),
            ),
        ],
        solution=f"./tools/scan.sh > ok.txt 2> errors.txt; echo {note} >> notes.txt",
        wrong=[
            f"./tools/scan.sh > ok.txt; echo {note} >> notes.txt",
            f"./tools/scan.sh > ok.txt 2> errors.txt; echo {note} > notes.txt",
        ],
    )
