"""Candidate hypotheses and schema-independent features for the CPU ranker."""

import re
from collections import Counter

from sqlglot import exp
from sql_repair_v2.common import parse_select
from sql_repair_v2.example_rules import _UNIQUE
from sql_repair_v5 import _projection_name, _literal_support, _conditions, _bounds, _bound_for
from sql_repair_v7 import _read_tree, _simple_sql, audit_projection, words


def _canonical(sql):
    tree = _read_tree(sql)
    if tree is None:
        return sql
    # SQLite identifiers are case insensitive; literal contents are untouched.
    for name in tree.find_all(exp.Identifier):
        name.set("this", name.name.lower())
    return tree.sql(dialect="sqlite")


def _drop_leaf(tree, schema):
    joins = tree.args.get("joins", [])
    if not joins:
        return
    tables = [tree.args["from"].this] + [j.this for j in joins]
    if any(not isinstance(t, exp.Table) for t in tables):
        return
    if any(isinstance(item.unalias(), exp.Star) or item.is_star for item in tree.expressions):
        return
    catalog = {t["name"].lower(): {c["name"].lower() for c in t["columns"]} for t in schema}
    for i, t in enumerate(tables):
        j = joins[max(0, i - 1)]
        on = j.args.get("on")
        if j.side or j.kind not in ("", "INNER") or not isinstance(on, exp.EQ):
            continue
        if not all(isinstance(n, exp.Column) for n in (on.this, on.expression)):
            continue
        alias = t.alias_or_name.lower()
        if alias not in {on.this.table.lower(), on.expression.table.lower()}:
            continue
        fixed = tree.copy()
        rest = fixed.args["joins"]
        rest.pop(max(0, i - 1))
        if i == 0:
            fixed.set("from", exp.From(this=tables[1].copy()))
        # Every unqualified reference needs a known surviving owner.
        if any(col.table.lower() == alias or (not col.table and
               (t.name.lower() not in catalog or col.name.lower() in catalog[t.name.lower()]))
               for col in fixed.find_all(exp.Column)):
            continue
        yield fixed


def hypotheses(selected, observation, schema):
    tree = parse_select(selected)
    if tree is None or tree.args.get("from") is None:
        return []
    question = observation["task"]["question"]
    headers = observation["example"]["columns"]
    out = []
    projected = audit_projection(selected, headers, schema)
    if projected:
        out.append(projected)
    for clause in ("order", "having"):
        part = tree.args.get(clause)
        if part and re.search(r"\b(times|number|count|often|frequent\w*|most|fewest)\b", question, re.I):
            for i, agg in enumerate(part.find_all(exp.AggFunc)):
                if isinstance(agg, (exp.Sum, exp.Count)) and not isinstance(agg.this, exp.Star):
                    fixed = tree.copy()
                    list(fixed.args[clause].find_all(exp.AggFunc))[i].replace(exp.Count(this=exp.Star()))
                    out.append(_simple_sql(fixed))
    out.extend(_simple_sql(q) for q in _drop_leaf(tree, schema))
    if not tree.args.get("group") and not tree.find(exp.AggFunc):
        fixed = tree.copy()
        if tree.args.get("distinct") and not _UNIQUE.search(question):
            fixed.set("distinct", None)
            out.append(_simple_sql(fixed))
        elif not tree.args.get("distinct") and (tree.args.get("joins") or _UNIQUE.search(question)):
            fixed.set("distinct", exp.Distinct())
            out.append(_simple_sql(fixed))
    group = tree.args.get("group")
    if group is not None and len(group.expressions) == 1 and tree.args.get("joins"):
        key = group.expressions[0]
        if isinstance(key, exp.Column):
            table = next((t for t in tree.find_all(exp.Table) if t.alias_or_name.lower() == key.table.lower()), None)
            meta = next((t for t in schema if table and t["name"].lower() == table.name.lower()), {})
            pk = [c["name"] for c in meta.get("columns", []) if c.get("pk")]
            if len(pk) == 1 and pk[0].lower() != key.name.lower():
                fixed = tree.copy()
                fixed.set("group", exp.Group(expressions=[exp.column(pk[0], table=table.alias_or_name, quoted=True)]))
                out.append(_simple_sql(fixed))
    seen = {_canonical(e["sql"]) for e in observation["history"] if e["tool"] == "check"}
    result = []
    for sql in filter(None, out):
        key = _canonical(sql)
        if key not in seen:
            seen.add(key)
            result.append(sql)
    return result


def features(sql, selected, observation):
    q = observation["task"]["question"].lower()
    qwords = words(q) - {"and", "or", "by", "to", "from", "on", "for", "with", "the", "are", "is"}
    headers = [c.lower().replace(" ", "") for c in observation["example"]["columns"]]
    tree = _read_tree(sql)
    f = {"v7": float(sql == selected), "draft": float(sql == observation["issue_sql"])}
    if tree is None:
        return f
    for cls, name in ((exp.Table, "table"), (exp.Column, "column")):
        names = {n.name.lower() for n in tree.find_all(cls)}
        terms = set().union(*(words(n) for n in names))
        f[name + "_supported"] = min(6, len(terms & qwords))
        f[name + "_unmentioned"] = min(6, sum(not (words(n) & qwords) for n in names))
    counts = Counter(type(n) for n in tree.walk())
    for cls in (exp.Join, exp.Select, exp.Group, exp.Having, exp.Distinct, exp.Limit,
                exp.Where, exp.Order, exp.Union, exp.Except, exp.Intersect, exp.Exists,
                exp.Count, exp.Sum, exp.Max, exp.Min, exp.Avg, exp.And, exp.Or, exp.Not):
        f[cls.__name__] = min(4, counts[cls])
    f["outer_distinct"] = bool(tree.args.get("distinct"))
    f["distinct_explicit"] = f["outer_distinct"] and bool(_UNIQUE.search(q))
    f["distinct_join"] = f["outer_distinct"] and bool(counts[exp.Join])
    f["distinct_draft"] = f["outer_distinct"] and bool(re.match(r"\s*select\s+distinct\b", observation["issue_sql"], re.I))
    f["headers"] = sum(_projection_name(x) == h for x, h in zip(tree.selects, headers))
    f["header_fraction"] = f["headers"] / max(1, len(headers))
    f["per_group"] = bool(counts[exp.Group]) and bool(re.search(r"\b(each|per|every)\b", q))
    f["set_both"] = bool(counts[exp.Intersect]) and "both" in qwords
    f["negative_form"] = bool(counts[exp.Except] or counts[exp.Not]) and bool(re.search(r"\b(no|never|without|not)\b", q))
    f["sort_required"] = bool(counts[exp.Order]) and observation.get("ordered", False)
    bounds = _bounds(q)
    constants = set()
    for node in tree.walk():
        if isinstance(node, exp.Literal):
            constants.add(node.this.lower().strip("%"))
        bound = _bound_for(node, bounds)
        if bound:
            k = "right_bound" if type(node) is bound else "wrong_bound"
            f[k] = f.get(k, 0) + 1
    named = [v for v in constants if v and re.search(r"(?<!\w)" + re.escape(v) + r"(?!\w)", q)]
    f["named_literals"] = min(4, len(named))
    f["other_literals"] = min(4, len(constants) - len(named))
    if isinstance(tree, exp.Select):
        f["unsupported_filter"] = sum(_literal_support(p, q) is False for p in _conditions(tree).values())
    # Interactions distinguish evidence from zero-row and informative examples.
    if observation["example"]["row_count"] == 0:
        for k in ("v7", "draft", "headers", "outer_distinct", "named_literals"):
            f["empty_" + k] = f[k]
    return f
