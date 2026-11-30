"""Conservative relationship-exclusion candidates built with SQLGlot ASTs.

The supported pattern is an outer entity joined through one or two equality
links, with a joined string column compared ``!=`` to a value named in an
explicitly negative relationship question. Moving those links into correlated
NOT EXISTS handles entities with both matching and nonmatching relationships,
as well as entities with no relationship at all.
"""

import re

from sqlglot import exp

from sql_repair_v2.common import make_candidate, parse_select


_RELATION_NEGATION = re.compile(
    r"\b(?:without|never)\b"
    r"|\b(?:has|have|with)\s+no\b"
    r"|\bnot\s+(?:any|compatible|associated|linked|related|connected|supported|"
    r"have|support|use|include|contain|offer|provide|teach|take|participate|"
    r"appear|belong|work)\b"
    r"|\b(?:don't|doesn't|didn't)\s+(?:have|support|use|include|contain|"
    r"offer|provide|teach|take|participate|appear|belong|work)\b"
    r"|\b(?:isn't|aren't|wasn't|weren't)\s+(?:compatible|associated|linked|"
    r"related|connected|supported)\b",
    re.IGNORECASE,
)


def _unwrap(expression):
    while isinstance(expression, exp.Paren):
        expression = expression.this
    return expression


def _conjuncts(expression):
    expression = _unwrap(expression)
    if isinstance(expression, exp.And):
        return _conjuncts(expression.this) + _conjuncts(expression.expression)
    return [expression]


def _excluded_value(expression):
    """Return the joined column and a string literal for != / NOT (=)."""
    expression = _unwrap(expression)
    if isinstance(expression, exp.Not):
        expression = _unwrap(expression.this)
        if not isinstance(expression, exp.EQ):
            return None
    elif not isinstance(expression, exp.NEQ):
        return None
    left, right = expression.this, expression.expression
    if isinstance(right, exp.Column) and isinstance(left, exp.Literal):
        left, right = right, left
    if (
        isinstance(left, exp.Column)
        and isinstance(right, exp.Literal)
        and right.is_string
        and right.this.strip()
    ):
        return left, right
    return None


def generate(sql, question, schema, feedback, example):
    """Return at most one evidenced NOT EXISTS alternative.

    This intentionally skips aggregates, stars, non-equality/branching joins,
    projected joined columns, extra joined-table filters, and ambiguous names.
    The official check tool, not this rule, decides public-example equivalence.
    """
    if not _RELATION_NEGATION.search(question.replace("\u2019", "'")):
        return []
    tree = parse_select(sql)
    if tree is None:
        return []
    if (
        tree.args.get("group")
        or tree.args.get("having")
        or tree.args.get("qualify")
        or tree.find(exp.AggFunc)
        or tree.find(exp.Window)
        or tree.find(exp.Star)
    ):
        return []
    from_clause = tree.args.get("from")
    joins = tree.args.get("joins") or []
    where = tree.args.get("where")
    if (
        from_clause is None
        or not isinstance(from_clause.this, exp.Table)
        or not 1 <= len(joins) <= 2
        or where is None
        or any(not isinstance(join.this, exp.Table) for join in joins)
    ):
        return []

    tables = [from_clause.this] + [join.this for join in joins]
    aliases = [table.alias_or_name for table in tables]
    alias_keys = [alias.casefold() for alias in aliases]
    if len(set(alias_keys)) != len(alias_keys):
        return []
    outer_alias = alias_keys[0]
    schema_columns = {
        table["name"].casefold(): {column["name"].casefold() for column in table["columns"]}
        for table in schema
    }
    columns_by_alias = {}
    for table, alias in zip(tables, alias_keys):
        if table.name.casefold() not in schema_columns or table.db or table.catalog:
            return []
        columns_by_alias[alias] = schema_columns[table.name.casefold()]
    actual_aliases = dict(zip(alias_keys, aliases))

    def resolve(column):
        if column.db or column.catalog or column.is_star:
            return None
        name = column.name.casefold()
        if column.table:
            alias = column.table.casefold()
            return alias if name in columns_by_alias.get(alias, set()) else None
        owners = [alias for alias, names in columns_by_alias.items() if name in names]
        return owners[0] if len(owners) == 1 else None

    def qualified_copy(expression):
        result = expression.copy()
        for column in result.find_all(exp.Column):
            owner = resolve(column)
            if owner is not None:
                column.set("table", exp.to_identifier(actual_aliases[owner]))
        return result

    select_aliases = {
        projection.alias.casefold()
        for projection in tree.expressions
        if isinstance(projection, exp.Alias)
    }

    def outer_only(expression, allow_alias=False):
        for column in expression.find_all(exp.Column):
            if resolve(column) == outer_alias:
                continue
            if allow_alias and not column.table and column.name.casefold() in select_aliases:
                continue
            return False
        return True

    # Removing joins may only preserve an entity-only projection and order.
    if not all(outer_only(projection) for projection in tree.expressions):
        return []
    if not any(resolve(column) == outer_alias for item in tree.expressions for column in item.find_all(exp.Column)):
        return []
    order = tree.args.get("order")
    if order is not None and not outer_only(order, allow_alias=True):
        return []

    join_conditions = []
    for index, join in enumerate(joins):
        if (
            (join.args.get("kind") or "").upper() not in ("", "INNER")
            or (join.args.get("side") or "").upper() not in ("", "LEFT")
            or join.args.get("method")
            or join.args.get("using")
            or join.args.get("on") is None
        ):
            return []
        terms = _conjuncts(join.args["on"])
        required_aliases = {alias_keys[index], alias_keys[index + 1]}
        for term in terms:
            if not (
                isinstance(term, exp.EQ)
                and isinstance(term.this, exp.Column)
                and isinstance(term.expression, exp.Column)
                and {resolve(term.this), resolve(term.expression)} == required_aliases
            ):
                return []
        join_conditions.append(qualified_copy(join.args["on"]))

    excluded = []
    outer_conditions = []
    for condition in _conjuncts(where.this):
        value = _excluded_value(condition)
        if value is not None and resolve(value[0]) == alias_keys[-1]:
            column, literal = value
            if literal.this.casefold() not in question.casefold():
                return []
            excluded.append((column, literal))
        elif outer_only(condition):
            outer_conditions.append(condition.copy())
        else:
            return []
    if len(excluded) != 1:
        return []

    column, literal = excluded[0]
    forbidden = exp.EQ(this=qualified_copy(column), expression=literal.copy())
    subquery = exp.Select(expressions=[exp.Literal.number(1)])
    subquery.set("from", exp.From(this=joins[0].this.copy()))
    # Subsequent links are inner joins: a forbidden non-NULL value must exist
    # at the far end of the complete relationship chain.
    if len(joins) == 2:
        subquery.set(
            "joins",
            [exp.Join(this=joins[1].this.copy(), on=join_conditions[1])],
        )
    subquery.set("where", exp.Where(this=exp.and_(join_conditions[0], forbidden)))
    anti_condition = exp.Not(this=exp.Exists(this=subquery))
    repaired = tree.copy()
    repaired.set("joins", [])
    repaired.set("where", exp.Where(this=exp.and_(*outer_conditions, anti_condition)))
    candidate = make_candidate(
        repaired,
        "negation",
        "Explicit negative relationship and a joined string inequality; exclude matching relationships with NOT EXISTS.",
        92,
    )
    return [candidate] if candidate is not None else []
