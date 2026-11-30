"""Small, evidence-gated GROUP BY, aggregate-function and HAVING repairs.

These are candidate hypotheses, never unconditional rewrites. The controller
must check each candidate with the official tool before selecting it.
"""

import re

from sqlglot import exp

from sql_repair_v2.common import make_candidate, parse_select


_AVERAGE = re.compile(r"\b(?:average|avg|mean)\b", re.I)
_SUM = re.compile(r"\b(?:total|sum|combined|altogether)\b", re.I)
_COUNT = re.compile(r"\b(?:how many|number of|count of|count the)\b", re.I)
_PER_GROUP = re.compile(r"\b(?:each|per|every)\b", re.I)
_RANK = re.compile(r"\b(?:most|fewest|largest|highest|greatest|least|lowest|smallest)\b", re.I)
_AGGREGATE_TYPES = (exp.Count, exp.Sum, exp.Avg, exp.Min, exp.Max)
_NUMERIC_TYPES = ("INT", "REAL", "FLOAT", "DOUBLE", "NUMERIC", "DECIMAL")


def _unaliased(expression):
    return expression.this if isinstance(expression, exp.Alias) else expression


def _terms(text):
    # A deliberately small stemmer: enough for Year/years and Degree/degrees.
    return {word[:-1] if word.endswith("s") and len(word) > 3 else word
            for word in re.findall(r"[a-z]+", text.lower())}


def _mentioned(column, question):
    return bool(_terms(column.name) & _terms(question))


def _plain_projections(tree):
    expressions = [_unaliased(item) for item in tree.expressions]
    if not expressions or any(not isinstance(item, exp.Column) or item.is_star
                              for item in expressions):
        return None
    return expressions


def _single_table_metadata(tree, column, schema):
    """Resolve a numeric measure only when one physical table is in scope."""
    source = tree.args.get("from") or tree.args.get("from_")
    if source is None or not isinstance(source.this, exp.Table) or tree.args.get("joins"):
        return None
    table = source.this
    if column.table and column.table.casefold() not in {
        table.name.casefold(), table.alias_or_name.casefold()
    }:
        return None
    table_schema = next((item for item in schema
                         if item["name"].casefold() == table.name.casefold()), None)
    if table_schema is None:
        return None
    return next((item for item in table_schema["columns"]
                 if item["name"].casefold() == column.name.casefold()), None)


def _numeric_measure(tree, column, schema):
    metadata = _single_table_metadata(tree, column, schema)
    if not metadata or metadata.get("pk"):
        return False
    declared_type = metadata.get("type", "").upper()
    return any(marker in declared_type for marker in _NUMERIC_TYPES)


def _put_group(tree, columns):
    tree.set("group", exp.Group(expressions=[column.copy() for column in columns]))


def _restore_grouped_projection(tree, question):
    """A projected key plus aggregate needs grouping when the question says each/per."""
    if tree.args.get("group") or tree.args.get("having") or not _PER_GROUP.search(question):
        return None
    keys = []
    aggregate_count = 0
    for item in tree.expressions:
        expression = _unaliased(item)
        if isinstance(expression, exp.Column) and not expression.is_star:
            keys.append(expression)
        elif isinstance(expression, _AGGREGATE_TYPES):
            aggregate_count += 1
        else:
            return None
    if not keys or not aggregate_count:
        return None
    repaired = tree.copy()
    _put_group(repaired, keys)
    return make_candidate(
        repaired, "aggregation",
        "Question requests each/per entity, but projected entity keys lack GROUP BY.",
        85,
    )


def _rank_grouped_measure(tree, question, schema):
    """Rank grouped SUM/AVG rather than an individual numeric record."""
    if tree.args.get("group") or tree.args.get("having"):
        return None
    order, limit = tree.args.get("order"), tree.args.get("limit")
    keys = _plain_projections(tree)
    if not keys or order is None or len(order.expressions) != 1 or limit is None:
        return None
    if not isinstance(limit.expression, exp.Literal) or limit.expression.this != "1":
        return None
    ordered = order.expressions[0]
    measure = ordered.this
    if not isinstance(measure, exp.Column) or measure.is_star:
        return None
    if any(key.name.casefold() == measure.name.casefold() for key in keys):
        return None
    if not _numeric_measure(tree, measure, schema) or not _mentioned(measure, question):
        return None
    if not (_PER_GROUP.search(question) or
            (_RANK.search(question) and any(_mentioned(key, question) for key in keys))):
        return None

    if _AVERAGE.search(question):
        aggregate_class = exp.Avg
    elif _SUM.search(question) or _COUNT.search(question) or re.search(r"\b(?:most|fewest)\b", question, re.I):
        aggregate_class = exp.Sum
    else:
        # "The year with highest height" alone does not imply summing heights.
        return None
    repaired = tree.copy()
    _put_group(repaired, keys)
    repaired.args["order"].expressions[0].set("this", aggregate_class(this=measure.copy()))
    return make_candidate(
        repaired, "aggregation",
        "Question links a group key to a total/average ranking of a numeric measure.",
        80,
    )


def _replace_aggregate(tree, question, schema):
    """Correct one explicit numeric aggregate intent without guessing its argument."""
    projected = [_unaliased(item) for item in tree.expressions]
    projected_aggregates = [item for item in projected if isinstance(item, (exp.Count, exp.Sum, exp.Avg))]
    if len(projected_aggregates) != 1:
        return None
    aggregate = projected_aggregates[0]
    column = aggregate.this
    if not isinstance(column, exp.Column) or column.is_star:
        return None
    metadata = _single_table_metadata(tree, column, schema)
    count_entities = bool(
        metadata and metadata.get("pk") and _COUNT.search(question)
        and not _AVERAGE.search(question)
        and re.search(r"\b(?:records?|rows?)\b", question, re.I)
    )
    if count_entities:
        target = exp.Count
        target_argument = exp.Star()
    elif not _mentioned(column, question) or not _numeric_measure(tree, column, schema):
        return None
    elif _AVERAGE.search(question):
        target = exp.Avg
        target_argument = column.copy()
    elif _SUM.search(question):
        # "Total number of people" means COUNT, not SUM(a numeric attribute).
        # A stored quantity such as quantity/count/number is a narrow exception.
        if _COUNT.search(question) and not (_terms(column.name) & {"quantity", "qty", "count", "number", "num", "total"}):
            return None
        target = exp.Sum
        target_argument = column.copy()
    else:
        return None
    if isinstance(aggregate, target):
        return None

    # Keep an aggregate repeated in ORDER/HAVING consistent, but never mix two
    # independent measures or change MIN/MAX extrema while fixing SUM/AVG.
    aggregates = list(tree.find_all(exp.AggFunc))
    signature = aggregate.sql(dialect="sqlite", normalize=True)
    if any(item.sql(dialect="sqlite", normalize=True) != signature for item in aggregates):
        return None
    repaired = tree.copy()
    for item in list(repaired.find_all(exp.AggFunc)):
        item.replace(target(this=target_argument.copy()))
    return make_candidate(
        repaired, "aggregation",
        "Question explicitly requests numeric total/average or counts records using a primary key.",
        75,
    )


def _conjuncts(expression):
    if isinstance(expression, exp.And):
        return _conjuncts(expression.this) + _conjuncts(expression.expression)
    return [expression]


def _all_columns_inside_aggregate(expression):
    for column in expression.find_all(exp.Column):
        node = column.parent
        while node is not None and node is not expression and not isinstance(node, exp.AggFunc):
            node = node.parent
        if not isinstance(node, exp.AggFunc):
            return False
    return True


def _aggregate_where_to_having(tree, question):
    """Move only aggregate AND-conjuncts; preserve ordinary row filters in WHERE."""
    where = tree.args.get("where")
    if where is None or not re.search(
        r"\b(?:count|number|many|average|mean|total|sum|at least|at most|more than|less than|greater than|fewer than)\b",
        question, re.I,
    ):
        return None
    ordinary, aggregated = [], []
    for condition in _conjuncts(where.this):
        if condition.find(exp.AggFunc) is None:
            ordinary.append(condition)
            continue
        if condition.find(exp.Or) is not None or not _all_columns_inside_aggregate(condition):
            return None
        aggregated.append(condition)
    if not aggregated:
        return None

    repaired = tree.copy()
    if not repaired.args.get("group"):
        keys = [_unaliased(item) for item in tree.expressions
                if isinstance(_unaliased(item), exp.Column)]
        if keys:
            if not _PER_GROUP.search(question):
                return None
            _put_group(repaired, keys)
        elif not any(isinstance(_unaliased(item), exp.AggFunc) for item in tree.expressions):
            return None
    repaired.set("where", exp.Where(this=exp.and_(*[item.copy() for item in ordinary]))
                 if ordinary else None)
    predicates = [item.copy() for item in aggregated]
    existing_having = tree.args.get("having")
    if existing_having is not None:
        predicates.insert(0, existing_having.this.copy())
    repaired.set("having", exp.Having(this=exp.and_(*predicates)))
    return make_candidate(
        repaired, "aggregation",
        "Aggregate predicates cannot run in WHERE; move only aggregate conjuncts to HAVING.",
        95,
    )


def generate(sql, question, schema, feedback, example):
    """Return a bounded set of aggregate hypotheses from SQL/question/schema."""
    tree = parse_select(sql)
    if tree is None:
        return []
    proposals = [
        _aggregate_where_to_having(tree, question),
        _restore_grouped_projection(tree, question),
        _rank_grouped_measure(tree, question, schema),
        _replace_aggregate(tree, question, schema),
    ]
    seen = set()
    candidates = []
    for candidate in proposals:
        if candidate is not None and candidate.sql not in seen:
            seen.add(candidate.sql)
            candidates.append(candidate)
    return candidates
