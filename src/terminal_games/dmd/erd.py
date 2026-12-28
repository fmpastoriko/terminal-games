import re
from collections import Counter

ENTITY = re.compile(r"^\s*(\w+)\s*\{\s*$")
ATTRIBUTE = re.compile(
    r'^\s*[\w\[\]()\-]+\s+(\w+)(?:\s+((?:PK|FK|UK)(?:\s*,\s*(?:PK|FK|UK))*))?(?:\s+"[^"]*")?\s*$'
)
LINK = re.compile(
    r"^\s*(\w+)\s+(\|o|\|\||\}o|\}\|)(?:--|\.\.)(o\||\|\||o\{|\|\{)\s+(\w+)\s*:\s*(\S.*?)\s*$"
)
ENDS = {
    "||": (True, False),
    "|o": (False, False),
    "o|": (False, False),
    "}o": (False, True),
    "o{": (False, True),
    "}|": (True, True),
    "|{": (True, True),
}
WORDS = {
    (True, False): "exactly one",
    (False, False): "zero or one",
    (False, True): "zero or more",
    (True, True): "one or more",
}


class ErdError(Exception):
    pass


def parse(text):
    tables, links = {}, []
    started, table = False, None
    for number, line in enumerate(text.splitlines(), 1):
        statement = line.strip()
        if not statement or statement.startswith("%%"):
            continue
        if not started:
            if statement != "erDiagram":
                raise ErdError("the first statement must be erDiagram")
            started = True
        elif table is not None and statement == "}":
            table = None
        elif table is not None and (match := ATTRIBUTE.match(line)):
            markers = re.findall(r"\w+", match[2] or "")
            table.setdefault(match[1].lower(), set()).update(markers)
        elif table is None and (match := ENTITY.match(line)):
            table = tables.setdefault(match[1].lower(), {})
        elif table is None and (match := LINK.match(line)):
            left, left_end, right_end, right, _ = match.groups()
            ends = ENDS[left_end], ENDS[right_end]
            links.append((left.lower(), *ends, right.lower()))
        elif table is not None or statement.split()[0] != "direction":
            raise ErdError(f"line {number} is not valid: {statement}")
    if not started:
        raise ErdError("the first statement must be erDiagram")
    if table is not None:
        raise ErdError("a table block is not closed with }")
    return tables, links


def check_tables(con, level, tables, links):
    known = [table["name"] for table in level["tables"]]
    return [f"{name} is missing" for name in known if name not in tables] + [
        f"{name} is not a table of this level" for name in tables if name not in known
    ]


def check_keys(con, level, tables, links):
    lines = []
    for table in level["tables"]:
        name = table["name"]
        drawn = tables[name]
        unknown = [column for column in drawn if column not in con.table(name).columns]
        if unknown:
            lines += [f"{name}: no column named {column}" for column in unknown]
            continue
        foreign = {
            column
            for link in level["links"]
            if link["child"] == name
            for column in link["columns"]
        }
        for marker, expected in (("PK", set(table["key"])), ("FK", foreign)):
            if {column for column in drawn if marker in drawn[column]} != expected:
                lines.append(f"{name}: {marker} columns are wrong")
    return lines


def check_relationships(con, level, tables, links):
    pairs = [(link["parent"], link["child"]) for link in level["links"]]
    expected = {frozenset(pair): " to ".join(pair) for pair in pairs}
    drawn = Counter(frozenset((left, right)) for left, _, _, right in links)
    lines = [
        f"{left} to {right} does not exist"
        for left, _, _, right in links
        if frozenset((left, right)) not in expected
    ]
    lines += [
        f"{name} is drawn {'twice' if drawn[pair] == 2 else f'{drawn[pair]} times'}"
        for pair, name in expected.items()
        if drawn[pair] > 1
    ]
    missing = len(expected.keys() - drawn.keys())
    if missing:
        noun = "relationship is" if missing == 1 else "relationships are"
        lines.append(f"{missing} {noun} missing")
    return lines


def ends_in_data(con, link, key):
    parent, child, columns = link["parent"], link["child"], link["columns"]
    on = " and ".join(f"p.{column} = c.{column}" for column in columns)
    group = ", ".join(f"p.{column}" for column in key)
    children = (
        f"select count(c.{columns[0]}) as n from {parent} p"
        f" left join {child} c on {on} group by {group}"
    )
    parents = f"select (select count(*) from {parent} p where {on}) as n from {child} c"
    ends = []
    for counts in (parents, children):
        low, high = con.execute(f"select min(n), max(n) from ({counts})").fetchone()
        ends.append((low > 0, high > 1))
    return ends


def check_cardinality(con, level, tables, links):
    keys = {table["name"]: table["key"] for table in level["tables"]}
    drawn = {}
    for left, left_end, right_end, right in links:
        drawn[left, right] = left_end, right_end
        drawn[right, left] = right_end, left_end
    for link in level["links"]:
        parent, child = link["parent"], link["child"]
        actual = ends_in_data(con, link, keys[parent])
        for name, got, expected in zip((parent, child), drawn[parent, child], actual):
            if got != expected:
                ends = f"you drew {WORDS[got]}, the data shows {WORDS[expected]}"
                return [f"{parent} to {child}: at {name} {ends}"]
    return []


CHECKS = {
    "tables": check_tables,
    "keys": check_keys,
    "relationships": check_relationships,
    "cardinality": check_cardinality,
}
NAMES = ["syntax", *CHECKS]


def run_checks(con, level, text):
    try:
        tables, links = parse(text)
    except ErdError as error:
        yield "syntax", [str(error)]
        return
    yield "syntax", None
    for name, check in CHECKS.items():
        failure = check(con, level, tables, links) or None
        yield name, failure
        if failure:
            return
