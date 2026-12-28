from terminal_games.shp.puzzle import Part, Puzzle

TITLE = "Columns"
NEW = ["cut", "tr"]
USES = ["sort", "uniq", "|", ">"]


def build(world):
    rng = world.rng
    file, *cities = world.words(9)
    people = world.words(30)
    rows = [(person, rng.choice(cities), rng.randint(2001, 2026)) for person in people]
    world.file(f"{file}.txt", "".join(f"{a};{b};{c}\n" for a, b, c in rows))
    expected = "".join(f"{city.upper()}\n" for city in sorted({row[1] for row in rows}))
    cut = f"cut -d ';' -f 2 {file}.txt"
    return Puzzle(
        intro=f"{file}.txt has three columns: name, city and year, "
        "with a semicolon between them.",
        parts=[
            Part(
                "Save the cities to cities.txt in capital letters, "
                "in alphabetical order, each city once.",
                lambda now: world.has("cities.txt", expected),
            ),
        ],
        solution=f"{cut} | tr a-z A-Z | sort | uniq > cities.txt",
        wrong=[
            f"{cut} | sort | uniq > cities.txt",
            f"{cut} | tr a-z A-Z | sort > cities.txt",
        ],
    )
