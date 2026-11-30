"""Generate bounded-scope SELECT repairs using public observations."""

import re

from sqlglot import exp

from sql_repair_v2.agent import hint_candidates
from sql_repair_v2.common import MAX_SQL_BYTES, parse_select, sql_key


_IDENTIFIER = r"[A-Za-z_][A-Za-z_0-9]*"
_AGGREGATES = {"count": exp.Count, "avg": exp.Avg, "sum": exp.Sum,
               "min": exp.Min, "max": exp.Max}
_AGGREGATE_HEADER = re.compile(
    rf"(COUNT|AVG|SUM|MIN|MAX)\(\s*(DISTINCT\s+)?(?:\w+\.)?({_IDENTIFIER}|\*)\s*\)", re.I
)


def _column(name, bindings):
    owners = [alias for alias, columns in bindings.items() if name.casefold() in columns]
    if len(owners) == 1:
        return exp.column(name, table=owners[0], quoted=True)
    return None


def _header_expression(label, bindings):
    if re.fullmatch(_IDENTIFIER, label):
        return _column(label, bindings)
    match = _AGGREGATE_HEADER.fullmatch(label)
    if match is None:
        return None
    function, distinct, name = match.groups()
    if name == "*":
        if distinct or function.casefold() != "count":
            return None
        argument = exp.Star()
    else:
        argument = _column(name, bindings)
        if argument is None:
            return None
    if distinct:
        argument = exp.Distinct(expressions=[argument])
    return _AGGREGATES[function.casefold()](this=argument)


def _rebuild_projection(tree, labels, bindings):
    if not labels or len(set(name.casefold() for name in labels)) != len(labels):
        return None
    projections = [_header_expression(name, bindings) for name in labels]
    if any(item is None for item in projections):
        return None
    if (not tree.args.get("group")
            and any(isinstance(item, exp.AggFunc) for item in projections)
            and any(isinstance(item, exp.Column) for item in projections)):
        return None
    fixed = tree.copy()
    fixed.set("expressions", projections)
    return fixed


def _without_joins(tree, tables, bindings):
    if len(tables) < 2 or any(item.is_star for item in tree.expressions):
        return
    for table in tables:
        alias = table.alias_or_name
        fixed = tree.copy()
        fixed.set("joins", [])
        fixed.set("from", exp.From(this=table.copy()))
        columns = list(fixed.find_all(exp.Column))
        if columns and all(
            (not column.table or column.table.casefold() == alias.casefold())
            and column.name.casefold() in bindings[alias] for column in columns
        ):
            yield fixed


def generate_candidates(observation, schema):
    """Return SQL in check order, excluding SQL already checked in the supplied history."""
    history = observation["history"]
    checked = dict.fromkeys(event["sql"] for event in history if event["tool"] == "check")
    hints = hint_candidates(history) or []
    sources = dict.fromkeys([*hints, observation["issue_sql"], *checked])
    labels = observation["example"].get("columns", [])
    catalog = {table["name"].casefold(): {col["name"].casefold() for col in table["columns"]}
               for table in schema}
    join_candidates, header_candidates = [], []
    for source in sources:
        if source not in checked:
            continue
        tree = parse_select(source)
        if tree is None or tree.args.get("from") is None:
            continue
        tables = [tree.args["from"].this] + [join.this for join in tree.args.get("joins", [])]
        if any(not isinstance(t, exp.Table) or t.name.casefold() not in catalog for t in tables):
            continue
        bindings = {t.alias_or_name: catalog[t.name.casefold()] for t in tables}
        join_candidates.extend(_without_joins(tree, tables, bindings))
        projected = _rebuild_projection(tree, labels, bindings)
        if projected is not None:
            header_candidates.append(projected)

    seen = {sql_key(sql) for sql in checked}
    candidates = []
    for tree in [*join_candidates, *header_candidates]:
        sql = tree.sql(dialect="sqlite")
        key = sql_key(sql)
        if key not in seen and len(sql.encode("utf-8")) <= MAX_SQL_BYTES:
            seen.add(key)
            candidates.append(sql)
    return candidates
