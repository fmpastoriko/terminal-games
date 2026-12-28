import base64

from terminal_games.shp.puzzle import Part, Puzzle

TITLE = "Not for reading"
NEW = ["base64", "strings"]
USES = ["grep", "|", "tr", ">"]


def build(world):
    rng = world.rng
    letter, picture, code, other = world.words(4)
    text = world.text(6)
    world.file(f"{letter}.txt", base64.encodebytes(text.encode()))
    world.file(
        f"{picture}.bin",
        rng.randbytes(4000)
        + f"\0old code: {other}\0".encode()
        + rng.randbytes(3000)
        + f"\0code: {code}\0".encode()
        + rng.randbytes(2000),
    )
    find = f"strings {picture}.bin | grep '^code: ' | cut -d ' ' -f 2"
    return Puzzle(
        intro=f"{letter}.txt is written in base64. {picture}.bin is not text, "
        "but there is text inside.",
        parts=[
            Part(
                f"Save the readable text of {letter}.txt to letter.txt.",
                lambda now: world.has("letter.txt", text),
            ),
            Part(
                f"{picture}.bin has a line that starts with code: . "
                "Answer with the word after it, in small letters.",
                lambda now: now.answer == code,
            ),
        ],
        solution=f'base64 -d {letter}.txt > letter.txt; answer "$({find})"',
        wrong=[
            f'base64 {letter}.txt > letter.txt; answer "$({find})"',
            f"base64 -d {letter}.txt > letter.txt; answer {other}",
        ],
        answer=code,
    )
