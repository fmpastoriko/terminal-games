import re

import pytest

from terminal_games.dmd import erd, levels

NUMBER = 4
DIAGRAMS = {
    int(path.parent.name): path.read_text()
    for path in sorted((levels.ROOT / "spoilers" / "dmd").glob("*/solution.mmd"))
}
OTHER_END = {"||": "|o", "|o": "||", "}o": "}|", "}|": "}o"}
OTHER_END |= {"o|": "||", "o{": "|{", "|{": "o{"}
DIAGRAM = (levels.ROOT / "spoilers" / "dmd" / "04" / "solution.mmd").read_text()
CUSTOMER_ORDERS = "customer |o--o{ orders : places"
PRODUCT_LINES = 'product ||--o{ order_line : "is sold in"'


def results(text, number=NUMBER):
    with levels.connect(number) as con:
        return list(erd.run_checks(con, levels.load(number), text))


def changed(*replacements):
    text = DIAGRAM
    for old, new in replacements:
        assert text.count(old) == 1
        text = text.replace(old, new)
    return text


def without_block(name):
    start = DIAGRAM.index(f"    {name} {{")
    end = DIAGRAM.index("}\n", start) + 2
    return DIAGRAM[:start] + DIAGRAM[end:]


def test_reference_diagram_passes():
    assert results(DIAGRAM) == [(name, None) for name in erd.NAMES]


@pytest.mark.parametrize(
    "new",
    [
        "orders }o--o| customer : belongs",
        "orders }o..o| customer : belongs",
    ],
)
def test_link_in_the_other_direction_passes(new):
    assert results(changed((CUSTOMER_ORDERS, new)))[-1] == ("cardinality", None)


def test_names_in_capitals_pass():
    lines = DIAGRAM.splitlines()
    names = [re.sub(r"\w{2,}", lambda word: word[0].upper(), x) for x in lines[1:]]
    text = "\n".join([lines[0], *names])
    assert results(text)[-1] == ("cardinality", None)


def test_comments_blank_lines_and_direction_are_skipped():
    text = "%% first\n\n" + changed(
        ("erDiagram\n", "erDiagram\n  direction LR\n\n  %% note\n"),
        ("int order_id PK, FK", 'int order_id PK, FK "part of the key"'),
    )
    assert results(text)[-1] == ("cardinality", None)


@pytest.mark.parametrize(
    "text, check, lines",
    [
        (
            changed((CUSTOMER_ORDERS, "customer ||--o{ orders : places")),
            "cardinality",
            [
                (
                    "customer to orders: at customer you drew exactly one,"
                    " the data shows zero or one"
                )
            ],
        ),
        (
            changed((CUSTOMER_ORDERS, "orders }o--|| customer : belongs")),
            "cardinality",
            [
                (
                    "customer to orders: at customer you drew exactly one,"
                    " the data shows zero or one"
                )
            ],
        ),
        (
            changed((PRODUCT_LINES, "product ||--o| order_line : sold")),
            "cardinality",
            [
                (
                    "product to order_line: at order_line you drew zero or one,"
                    " the data shows zero or more"
                )
            ],
        ),
        (
            changed((PRODUCT_LINES, "product ||--|{ order_line : sold")),
            "cardinality",
            [
                (
                    "product to order_line: at order_line you drew one or more,"
                    " the data shows zero or more"
                )
            ],
        ),
        (
            changed((CUSTOMER_ORDERS, "")),
            "relationships",
            ["1 relationship is missing"],
        ),
        (
            changed((CUSTOMER_ORDERS, ""), (PRODUCT_LINES, "")),
            "relationships",
            ["2 relationships are missing"],
        ),
        (
            DIAGRAM + "city ||--o{ orders : receives\n",
            "relationships",
            ["city to orders does not exist"],
        ),
        (
            DIAGRAM + "orders }o--o| customer : belongs\n",
            "relationships",
            ["customer to orders is drawn twice"],
        ),
        (
            DIAGRAM + f"{CUSTOMER_ORDERS}\n" * 2,
            "relationships",
            ["customer to orders is drawn 3 times"],
        ),
        (
            changed(("int customer_id FK", "int customer_id")),
            "keys",
            ["orders: FK columns are wrong"],
        ),
        (
            changed(("int line_no PK", "int line_no")),
            "keys",
            ["order_line: PK columns are wrong"],
        ),
        (
            changed(("date order_date", "date ordr_date")),
            "keys",
            ["orders: no column named ordr_date"],
        ),
        (without_block("product"), "tables", ["product is missing"]),
        (
            DIAGRAM + "invoice {\n}\n",
            "tables",
            ["invoice is not a table of this level"],
        ),
        (
            changed((CUSTOMER_ORDERS, "customer -> orders")),
            "syntax",
            ["line 3 is not valid: customer -> orders"],
        ),
        (
            changed((CUSTOMER_ORDERS, "int customer_id")),
            "syntax",
            ["line 3 is not valid: int customer_id"],
        ),
        (
            changed(("date order_date", CUSTOMER_ORDERS)),
            "syntax",
            [f"line 22 is not valid: {CUSTOMER_ORDERS}"],
        ),
        (
            changed(("erDiagram\n", "")),
            "syntax",
            ["the first statement must be erDiagram"],
        ),
        ("", "syntax", ["the first statement must be erDiagram"]),
        (
            DIAGRAM.rstrip().removesuffix("}"),
            "syntax",
            ["a table block is not closed with }"],
        ),
    ],
)
def test_changed_diagram_fails_at_the_right_check(text, check, lines):
    *passed, last = results(text)
    assert last == (check, lines)
    assert [name for name, _ in passed] == erd.NAMES[: erd.NAMES.index(check)]
    assert all(failure is None for _, failure in passed)


@pytest.mark.parametrize(
    "link, left, right",
    [
        ("a ||--|| b : x", (True, False), (True, False)),
        ("a |o--o| b : x", (False, False), (False, False)),
        ("a }o--o{ b : x", (False, True), (False, True)),
        ("a }|--|{ b : x", (True, True), (True, True)),
    ],
)
def test_end_markers(link, left, right):
    assert erd.parse(f"erDiagram\n{link}") == ({}, [("a", left, right, "b")])


@pytest.mark.parametrize("number", DIAGRAMS)
def test_every_reference_diagram_passes(number):
    assert results(DIAGRAMS[number], number) == [(name, None) for name in erd.NAMES]


@pytest.mark.parametrize("number", DIAGRAMS)
def test_every_wrong_end_fails(number):
    text = DIAGRAMS[number]
    links = [line for line in text.splitlines() if erd.LINK.match(line)]
    assert len(links) == len(levels.load(number)["links"])
    for link in links:
        left, right = erd.LINK.match(link).group(2, 3)
        for wrong in (
            link.replace(f"{left}--", f"{OTHER_END[left]}--"),
            link.replace(f"--{right}", f"--{OTHER_END[right]}"),
        ):
            assert wrong != link
            name, failure = results(text.replace(link, wrong), number)[-1]
            assert (name, bool(failure)) == ("cardinality", True)


@pytest.mark.parametrize("number", DIAGRAMS)
def test_every_missing_marker_fails(number):
    lines = DIAGRAMS[number].splitlines()
    for index, line in enumerate(lines):
        for marker in (" PK", " FK"):
            if marker in line and erd.ATTRIBUTE.match(line):
                changed = line.replace(f"{marker},", "").replace(marker, "").rstrip(",")
                text = "\n".join([*lines[:index], changed, *lines[index + 1 :]])
                assert results(text, number)[-1][0] == "keys"
