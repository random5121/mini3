"""Build SQL hypotheses from the requested result grain and grounded predicates."""

import itertools
import re

from sqlglot import exp
from sql_repair_v2.common import parse_select
from sql_repair_v2.example_rules import _UNIQUE
from sql_repair_v3.rules import _header_expression
from sql_repair_v5 import _bounds
from sql_repair_v6 import _column
from sql_repair_v7 import _grouping, _header, _ordering, _predicates, audit_projection, words
from sql_repair_v8 import _drop_leaf


def _mentioned(name, terms):
    parts = words(name)
    return bool(parts) and parts <= terms


def foreign_key_edit(sql, graph, q):
    """Correct an equality between two tables when the schema identifies its role."""
    tree = parse_select(sql)
    if tree is None:
        return None
    tables = {t.alias_or_name.lower(): t.name.lower() for t in tree.find_all(exp.Table)}
    terms = words(q)
    changed = False
    for join in tree.args.get("joins", []):
        on = join.args.get("on")
        if not isinstance(on, exp.EQ) or not all(isinstance(c, exp.Column) for c in (on.this, on.expression)):
            continue
        left, right = on.this, on.expression
        a, b = tables.get(left.table.lower()), tables.get(right.table.lower())
        edges = [(x, y) for target, x, y, inferred in graph.edges.get(a, ()) if target == b and not inferred]
        if not edges:
            continue
        current = (left.name.lower(), right.name.lower())
        def evidence(edge):
            return len(((words(edge[0]) | words(edge[1])) - words(a) - words(b)) & terms)
        edges.sort(key=lambda pair: (-evidence(pair), pair))
        if len(edges) > 1 and evidence(edges[0]) == evidence(edges[1]):
            continue
        best = edges[0]
        if current == best or (current in edges and evidence(current) >= evidence(best)):
            continue
        on.set("this", _column(left.table, best[0]))
        on.set("expression", _column(right.table, best[1]))
        changed = True
    return tree.sql(dialect="sqlite") if changed else None


def edits(sql, obs, schema):
    """Try locally justified edits without discarding the rest of the query."""
    q = obs["task"]["question"]
    labels = obs["example"]["columns"]
    tree = parse_select(sql)
    if tree is None:
        return
    aligned = audit_projection(sql, labels, schema)
    if aligned:
        yield aligned
        tree = parse_select(aligned)
    if tree is None or not tree.args.get("from"):
        return
    terms = words(q)
    # A lookup that contributes no column, restriction or requested entity
    # can multiply or discard rows. Compare the smaller join with real data.
    for smaller in _drop_leaf(tree, schema):
        before = {t.name for t in tree.find_all(exp.Table)}
        after = {t.name for t in smaller.find_all(exp.Table)}
        removed_terms = set().union(*(words(t) for t in before - after))
        used_terms = set().union(*(words(t) for t in after))
        unqualified_count = (tree.find(exp.Count) is not None and not tree.args.get("group")
                             and re.search(r"how many|number of|count", q, re.I))
        if not unqualified_count and not ((removed_terms - used_terms) & terms):
            yield smaller.sql(dialect="sqlite")
    entity_set = re.search(r"^(?:who are all|which .+? (?:have|has)\b)|\bcontains?\b", q, re.I)
    if tree.args.get("distinct") and not (_UNIQUE.search(q) or entity_set):
        fixed = tree.copy()
        fixed.set("distinct", None)
        yield fixed.sql(dialect="sqlite")

    # Frequency is measured in rows unless the question asks for different
    # entities. Keep comparisons, direction and LIMIT from the source.
    if _grouping(q) or re.search(r"\b(number of times|most often|most frequently)\b", q, re.I):
        order = tree.args.get("order")
        if order and tree.args.get("group") and len(order.expressions) == 1 and not _UNIQUE.search(q):
            target = order.expressions[0].this
            if isinstance(target, (exp.Sum, exp.Count)) and not isinstance(target.this, exp.Star):
                fixed = tree.copy()
                fixed.args["order"].expressions[0].set("this", exp.Count(this=exp.Star()))
                yield fixed.sql(dialect="sqlite")


def _grounded_filters(q, trees, linked, graph, projection_tables):
    terms = words(q)
    mentions = set()
    source_literals = set()
    for tree in trees:
        for op in tree.walk():
            if isinstance(op, (exp.EQ, exp.NEQ, exp.Like)) and isinstance(op.this, exp.Column):
                lit = op.expression
                if isinstance(lit, exp.Literal) and lit.is_string:
                    value = lit.this.strip("% ").casefold()
                    source_literals.add(value)
                    mentions.add((op.this.name.lower(), value))
    # Prefer a complete place/person name over a word inside the same span.
    matches = []
    for value in sorted(linked, key=lambda s: (-len(s), s)):
        if not value or any(re.search(r"(?<!\w)" + re.escape(value) + r"(?!\w)", v)
                            for v, _ in matches):
            continue
        candidates = linked[value]
        def affinity(record):
            table, col, _ = record
            return (4 * ((col, value) in mentions) + 2 * _mentioned(col, terms)
                    + _mentioned(table, terms) + (table in projection_tables))
        ranked = sorted(candidates, key=affinity, reverse=True)
        if len(ranked) > 1 and affinity(ranked[0]) == affinity(ranked[1]):
            continue
        table, col, stored = ranked[0]
        if value not in source_literals and (len(value) < 2 or words(value) & (words(col) | words(table))):
            continue
        negative = re.search(r"\b(?:not|except|other than)\s+['\"]?" + re.escape(value) + r"(?!\w)", q)
        op = exp.NEQ if negative else exp.EQ
        matches.append((value, (table, op(this=_column(table, col), expression=exp.Literal.string(stored)))))

    # Keep question-supported numeric conditions. An observed spelling can
    # replace a guessed column or case without erasing an independent bound.
    bounds = _bounds(q)
    known = {v for v, _ in matches}
    results = []
    for tree in trees:
        seed = []
        for table, pred in _predicates(tree, graph, q):
            value = pred.expression
            if value.this.strip().casefold() in known:
                continue
            if value.is_number and value.this in bounds:
                pred = bounds[value.this](this=pred.this.copy(), expression=value.copy())
            seed.append((table, pred))
        results.append([m for _, m in matches] + seed)
    return results or [[m for _, m in matches]]


def builds(obs, graph, trees, linked):
    q = obs["task"]["question"].lower()
    terms = words(q)
    labels = obs["example"]["columns"]
    fields = [_header(h) for h in labels]
    if not fields or None in fields or len(fields) > 6:
        return []
    sources = {t.name.lower() for tree in trees for t in tree.find_all(exp.Table)}
    scores = {t: 3 * _mentioned(t, terms) + len(words(t) & terms) + (t in sources)
              for t in graph.columns}
    tables = sorted(scores, key=lambda t: -scores[t])
    owners = [[t for t in tables if field in graph.columns[t]][:3] if field != "*" else [None]
              for field in fields]
    neg = re.search(r"\b(without|never|no|none|not|not any|don't|doesn't|didn't)\b", q)
    both = re.search(r"\b(both|as well as)\b", q)
    count = any(label.lower().startswith("count(") for label in labels)
    grouped = _grouping(q) or ("high" if re.search(
        r"most (?:often|frequently)|\bmost\b.{0,30}\b(?:times|operated|provided)\b", q) else None)
    result = {}
    for assignment in itertools.islice(itertools.product(*owners), 24):
        projected = list(dict.fromkeys(t for t in assignment if t))
        exprs = [_header_expression(h, {t: graph.columns[t]} if t else {}) for h, t in zip(labels, assignment)]
        if any(e is None for e in exprs):
            continue
        keys = [e for e in exprs if isinstance(e, exp.Column)]
        filter_sets = _grounded_filters(q, trees, linked, graph, projected)
        for base in [projected] if projected else [[t] for t in tables[:3]]:
            extra = [t for t in tables if t not in base and _mentioned(t, terms)]
            universe = graph.joined(base)
            if universe is None:
                continue
            universe.set("expressions", [e.copy() for e in exprs])
            for filters in filter_sets:
                by_sql = {p.sql(): (t, p) for t, p in filters}
                filters = list(by_sql.values())
                needed = list(dict.fromkeys(base + [t for t, _ in filters]))
                # A mentioned fact table may supply existence or the rows
                # being counted even when none of its columns is projected.
                for more in [[], *[[t] for t in extra[:2] if t not in needed]]:
                    query = graph.joined(needed + more)
                    if query is None:
                        continue
                    query.set("expressions", [e.copy() for e in exprs])
                    score = (sum(scores[t] for t in base) / len(base) + 5 * len(filters)
                             + len({t for t in needed if _mentioned(t, terms)})
                             + (3 if more and (neg or grouped or count) else -1 if more else 0)
                             - .25 * len(query.args.get("joins", [])))
                    preds = [p.copy() for _, p in filters]
                    if both and len(preds) == 2 and keys and not count:
                        candidate = exp.Intersect(this=query.where(preds[0]), expression=query.where(preds[1]),
                                                  distinct=True)
                        result[candidate.sql(dialect="sqlite")] = score + 10
                    if preds:
                        combine = exp.or_ if re.search(r"\bor\b", q) else exp.and_
                        query = query.where(combine(*preds))
                    if neg and (preds or more) and len(keys) == len(exprs) and not any(isinstance(p, exp.NEQ) for p in preds):
                        candidate = exp.Except(this=universe.copy(), expression=query.copy(), distinct=True)
                        result[candidate.sql(dialect="sqlite")] = score + 10
                    if _UNIQUE.search(q) and not count:
                        query.set("distinct", exp.Distinct())
                    if keys and (count or grouped):
                        query = query.group_by(*(k.copy() for k in keys))
                    if grouped and keys:
                        limit = re.search(r"\btop\s+(\d+)", q)
                        query = query.order_by(exp.Ordered(this=exp.Count(this=exp.Star()),
                                               desc=grouped == "high")).limit(int(limit[1]) if limit else 1)
                    elif obs["ordered"]:
                        order = _ordering(q, graph, needed + more)
                        if not order and len(keys) == 1 and re.search(r"ascending|descending|alphabetical", q):
                            order = exp.Ordered(this=keys[0].copy(), desc="descending" in q)
                        if not order:
                            continue
                        order.set("nulls_first", not order.args.get("desc"))
                        query = query.order_by(order)
                    key = query.sql(dialect="sqlite")
                    result[key] = max(score, result.get(key, -1000))
    return sorted(result, key=result.get, reverse=True)
