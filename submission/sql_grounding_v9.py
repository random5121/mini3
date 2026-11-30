"""Link words in the current question to stored values through one public execute."""

import re
from collections import defaultdict

from sqlglot import exp
from sql_repair_v2.common import MAX_SQL_BYTES
from sql_repair_v7 import words


STOP = set("""a an and are as at be by can did do does each find for from give had
has have how in is it list many me most name names number of on or order please
return show some tell that the their them there these they this those to was were
what when where which who whose will with without all any no not per more than
less least only both number count how many between ordered ascending descending""".split())


def tokens(text):
    return re.findall(r"[\w]+(?:[-'./:][\w]+)*", text.casefold())


def question_values(question, sources):
    # Prefer quoted terms and draft literals, then short contiguous noun phrases.
    # Never use cells from the example as constants in a submitted query.
    named = {v.strip().casefold() for v in re.findall(r"""["']([^"']{1,80})["']""", question)}
    for tree in sources:
        for lit in tree.find_all(exp.Literal):
            s = str(lit.this).strip("% ").casefold()
            if lit.is_string and s and s in question.casefold():
                named.add(s)
    result = set(named)
    terms = tokens(question)
    for i, term in enumerate(terms):
        if term in STOP:
            continue
        for j in range(i + 1, min(len(terms), i + 4) + 1):
            part = terms[i:j]
            if part[-1] not in STOP and not any(x in {"and", "or", "than"} for x in part):
                result.add(" ".join(part))
    return {s for s in result if 0 < len(s) <= 80}, named


def probe(observation, schema, trees):
    question = observation["task"]["question"]
    values, named = question_values(question, trees)
    if not values:
        return None
    names = {t.name.lower() for tree in trees for t in tree.find_all(exp.Table)}
    references = {c.name.lower() for tree in trees for c in tree.find_all(exp.Column)}
    projected = {x.lower() for x in observation["example"]["columns"]}
    terms = words(question)
    columns = []
    for table in schema:
        t = table["name"]
        for meta in table["columns"]:
            c = meta["name"]
            if not re.search("CHAR|TEXT|CLOB|VARCHAR", meta["type"], re.I):
                continue
            priority = (3 * (c.lower() in references) + 2 * (t.lower() in names)
                        + 2 * bool(words(t) & terms) + 2 * bool(words(c) & terms)
                        - (c.lower() in projected))
            columns.append((-priority, t, c))
    if not columns:
        return None
    # One lexical lookup across a bounded set of textual fields. Each row of
    # its result identifies an observed schema field and a stored spelling.
    # Bind ids locally so untrusted identifiers/values stay SQLGlot-quoted.
    slots = [(t, c) for _, t, c in sorted(columns)[:12]]
    values = sorted(values, key=lambda s: (s not in named, -len(s), s))[:120]
    # A single shared CTE avoids copying the search vocabulary into each arm.
    vocab_name = "question_vocabulary"
    schema_names = {table["name"].lower() for table in schema}
    while vocab_name in schema_names:
        vocab_name += "_"
    vocab = f"WITH {vocab_name}(value) AS (VALUES " + ", ".join(
        "(" + exp.Literal.string(v).sql(dialect="sqlite") + ")" for v in values) + ") "
    arms = []
    for i, (t, c) in enumerate(slots):
        field = exp.to_identifier(c, quoted=True).sql(dialect="sqlite")
        table = exp.to_identifier(t, quoted=True).sql(dialect="sqlite")
        arms.append(f"SELECT DISTINCT {i} AS slot, {field} AS spelling FROM {table} "
                    f"WHERE LOWER(TRIM({field})) IN (SELECT value FROM {vocab_name})")
    # SQLite requires compound ORDER BY expressions to be result columns.
    query = vocab + "SELECT slot, spelling FROM (" + " UNION ALL ".join(arms) + (
        ") ORDER BY LENGTH(spelling) DESC, slot, spelling LIMIT 9")
    return (query, slots) if len(query.encode("utf8")) <= MAX_SQL_BYTES else None


def links(feedback, slots):
    result = defaultdict(list)
    if feedback.get("ok"):
        for i, value in feedback["rows"]:
            if type(i) is int and 0 <= i < len(slots) and isinstance(value, str):
                t, c = slots[i]
                result[value.strip().casefold()].append((t.lower(), c.lower(), value))
    return result
