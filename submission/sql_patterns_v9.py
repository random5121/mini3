"""Constrained relational patterns, grounded in the question and public schema."""

import re

from sqlglot import exp
from sql_intent_v8 import _universal
from sql_repair_v3.rules import _header_expression
from sql_repair_v5 import _bounds
from sql_repair_v6 import _column
from sql_repair_v7 import _grouping, _header, words


_NUMBERS = dict(zip("one two three four five six seven eight nine ten".split(), range(1, 11)))
_EXTREME = re.compile(
    r"\b(highest|largest|greatest|maximum|most recent(?:ly)?|latest|oldest|longest|"
    r"lowest|smallest|minimum|earliest|youngest|shortest|cheapest|most expensive)\b")


def pattern_cues(q):
    return bool(_EXTREME.search(q) or _grouping(q) or re.search(
        r"\b(both|never|without|no|not|each|every|all|most|fewest|at least|at most|"
        r"more than|less than|fewer than)\b", q))


def _extreme_column(cue, q, table, columns):
    phrase = q[cue.end():].split()
    terms = words(" ".join(phrase[:5]))
    contextual = {
        "youngest": {"age"}, "oldest": {"age"}, "cheapest": {"price", "cost"},
        "most expensive": {"price", "cost"}, "latest": {"date", "year", "time"},
        "earliest": {"date", "year", "time"}, "most recently": {"date", "time", "year"},
        "most recent": {"date", "time", "year"},
        "longest": {"length", "duration"}, "shortest": {"length", "duration"},
    }.get(cue[0], set())
    ranked = []
    for col in columns:
        tokens = words(col) - words(table)
        if tokens:
            score = 3 * len(contextual & tokens) + 2 * len(terms & tokens)
            if score:
                ranked.append((score, col))
    ranked.sort(reverse=True)
    if ranked and (len(ranked) == 1 or ranked[0][0] > ranked[1][0]):
        return _column(table, ranked[0][1])
    return None


def patterns(obs, graph, trees, selected):
    q = obs["task"]["question"].lower()
    labels = obs["example"]["columns"]
    terms = words(q)
    if not labels or not trees:
        return
    if selected and re.search(r"\bthan\b.*\b(all|every)\b", q):
        yield from _universal(selected)
    # Two requested populations with the same attributes can be represented
    # by UNION even if the draft incorrectly joins them side by side.
    fields = [_header(h) for h in labels]
    owners = [t for t, cols in graph.columns.items() if all(f in cols or f == "*" for f in fields)]
    if not owners:
        return
    source_tables = {t.name.lower() for tree in trees for t in tree.find_all(exp.Table)}
    owners.sort(key=lambda t: (bool(words(t)) and words(t) <= terms,
                               t in source_tables, len(words(t) & terms)), reverse=True)
    named = [t for t in owners if words(t) and words(t) <= terms]
    if (len(named) == 2 and " and " in q and not obs["ordered"]
            and all(re.fullmatch(r"\w+", h) for h in labels)
            and not re.search(r"\b(where|with|whose|who|that|both|each)\b", q)):
        sides = [graph.joined([t]).select(*[_column(t, h) for h in labels]) for t in named]
        yield exp.Union(this=sides[0], expression=sides[1], distinct=True).sql(dialect="sqlite")
    num_q = re.sub(r"\b(" + "|".join(_NUMBERS) + r")\b", lambda m: str(_NUMBERS[m[0]]), q)
    bounds = _bounds(num_q)
    freq = _grouping(q) or ("high" if re.search(r"\bmost (?:often|frequently)\b", q) else None)
    cue = _EXTREME.search(q)
    count_out = any(h.lower().startswith("count(") for h in labels)
    same_entity = not re.search(r"\b(without|except|never|no|not|both|whose|where|"
                                r"located|named|called|either|between)\b", q)
    for t in owners[:2]:
        projs = [_header_expression(h, {t: graph.columns[t]}) for h in labels]
        if any(p is None for p in projs):
            continue
        keys = [p for p in projs if isinstance(p, exp.Column)]
        if not keys or not same_entity:
            continue
        base = graph.joined([t])
        base.set("expressions", projs)
        # Do not silently drop a question-supported literal restriction.
        if any(str(lit.this).lower().strip("%") in q for tree in trees for lit in tree.find_all(exp.Literal)
               if lit.is_string and lit.this and not lit.this.isdigit()):
            continue
        if cue and obs["ordered"] and not freq and not bounds and len(keys) == len(projs):
            metric = _extreme_column(cue, q, t, graph.columns[t])
            if metric is not None:
                low = cue[0] in {"lowest", "smallest", "minimum", "earliest", "youngest", "shortest", "cheapest"}
                yield base.order_by(exp.Ordered(this=metric, desc=not low, nulls_first=low)).limit(1).sql(dialect="sqlite")
        group_bound = len(bounds) == 1 and (re.search(r"\b(times|records?|different|distinct)\b", q)
                    or any(tree.find(exp.Having) for tree in trees))
        if not (freq or group_bound or count_out and re.search(r"\b(each|per)\b", q)):
            continue
        # Group an entity by its key, or a category by the projected attribute.
        # A declared relation supplies the events counted for that entity.
        others = [u for u in graph.columns if u != t and words(u) - words(t)
                  and (words(u) - words(t)) <= terms and graph.path(t, u)]
        others.sort(key=lambda u: (u in source_tables, len(words(u) & terms)), reverse=True)
        targets = [*others[:2], None]
        for u in targets:
            query = graph.joined([t, u] if u else [t])
            query.set("expressions", [p.copy() for p in projs])
            path = graph.path(t, u) if u else None
            groups = [keys]
            if path:
                # Use the related row's FK when ranking populations. Besides
                # handling homonyms this retains SQLite's group-key tie order.
                a, ca, b, cb = path[0]
                groups.insert(0, [_column(b, cb)])
            for group in groups:
                fixed = query.group_by(*(k.copy() for k in group))
                if group_bound:
                    number, op = next(iter(bounds.items()))
                    fixed = fixed.having(op(this=exp.Count(this=exp.Star()),
                                            expression=exp.Literal.number(number)))
                if freq and obs["ordered"]:
                    top = re.search(r"\btop\s+(\d+)", q)
                    fixed = fixed.order_by(exp.Ordered(this=exp.Count(this=exp.Star()),
                        desc=freq == "high", nulls_first=freq != "high")).limit(int(top[1]) if top else 1)
                elif obs["ordered"]:
                    continue
                yield fixed.sql(dialect="sqlite")
