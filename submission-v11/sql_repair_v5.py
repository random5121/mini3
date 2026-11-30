"""Compare queries that already match an empty public example."""

import re

import sqlglot
from sqlglot import exp
from sqlglot.errors import SqlglotError

from sql_repair_v2.aggregation_rules import _terms
from sql_repair_v2.common import make_candidate, parse_select
from sql_repair_v2.example_rules import _align_projection, _UNIQUE
from sql_repair_v4 import _conditions, _literal_support


_COMPARATORS = (
    (r"at least|no less than|greater than or equal to", exp.GTE),
    (r"at most|no more than|less than or equal to", exp.LTE),
    (r"more than|greater than|over|above|older than", exp.GT),
    (r"less than|fewer than|below|under|younger than", exp.LT),
)
_BOUNDS = re.compile(r"\b(" + "|".join(s for s, _ in _COMPARATORS)
                     + r")\s+(-?\d+(?:\.\d+)?)\b", re.I)
_STOP = set("the of a an at to in by or and with on as is for all from id".split())


def _bounds(question):
    by_number = {}
    for match in _BOUNDS.finditer(question.lower()):
        phrase, number = match.groups()
        # In "except items costing more than 20" the outer exclusion can
        # reverse the inequality. Abstain when that scope is uncertain.
        prefix = re.split(r"[.;?!]", question[:match.start()].lower())[-1]
        if re.search(r"\b(other than|except|excluding|exclude|without|not|neither)\b", prefix):
            continue
        bound = next(kind for pattern, kind in _COMPARATORS if re.fullmatch(pattern, phrase))
        by_number.setdefault(number, set()).add(bound)
    return {number: next(iter(kinds)) for number, kinds in by_number.items() if len(kinds) == 1}


def _bound_for(node, bounds):
    if (isinstance(node, (exp.LT, exp.LTE, exp.GT, exp.GTE, exp.EQ))
            and isinstance(node.this, (exp.Column, exp.AggFunc))
            and isinstance(node.expression, exp.Literal) and node.expression.is_number):
        return bounds.get(node.expression.this)
    return None


def _projection_name(item):
    item = item.unalias()
    if isinstance(item, exp.Column):
        return item.name.casefold()
    if isinstance(item, exp.AggFunc):
        local = item.copy()
        for col in local.find_all(exp.Column):
            col.set("table", None)
        return local.sql(dialect="sqlite").casefold().replace(" ", "")
    return None


def evidence(sql, question, headers):
    """Integer evidence score. Alias text alone never earns header credit."""
    try:
        tree = sqlglot.parse_one(sql, read="sqlite")
    except (SqlglotError, ValueError, RecursionError):
        return None
    if not isinstance(tree, (exp.Select, exp.SetOperation)):
        return None
    score = 0
    for item, header in zip(tree.selects, headers):
        name = _projection_name(item)
        if name and name == header.casefold().replace(" ", ""):
            score += 4

    terms = _terms(question) - _STOP
    identifiers = set()
    literals = set()
    bounds = _bounds(question)
    for node in tree.walk():
        if isinstance(node, (exp.Column, exp.Table)):
            identifiers.update(_terms(node.name))
        if isinstance(node, exp.Literal) and node.is_string:
            value = node.this.strip("%").strip()
            if value and re.search(r"(?<!\w)" + re.escape(value) + r"(?!\w)", question, re.I):
                literals.add(value.casefold())
        bound = _bound_for(node, bounds)
        if bound:
            score += 3 if type(node) is bound else -3
    # Matching "museum" inside the same requested name as "US museum" does
    # not supply a second, independent predicate cue.
    maximal = [value for value in literals if not any(
        value != other and re.search(r"(?<!\w)" + re.escape(value) + r"(?!\w)", other)
        for other in literals)]
    score += len(terms & identifiers) + 3 * len(maximal)
    if isinstance(tree, exp.Select):
        if _UNIQUE.search(question) and tree.args.get("distinct"):
            score += 2
        for predicate in _conditions(tree).values():
            if _literal_support(predicate, question) is False:
                score -= 4
    return score


def challenge_candidates(sql, feedback, observation):
    """Construct alternatives to a passing query where an observable cue disagrees."""
    tree = parse_select(sql)
    if tree is None:
        return []
    question = observation["task"]["question"]
    aligned = _align_projection(tree, feedback["columns"], observation["example"]["columns"])
    proposals = [aligned] if aligned else []
    bounds = _bounds(question)
    for clause in ("where", "having"):
        if not tree.args.get(clause):
            continue
        for i, node in enumerate(tree.args[clause].walk()):
            bound = _bound_for(node, bounds)
            if bound and type(node) is not bound:
                fixed = tree.copy()
                target = list(fixed.args[clause].walk())[i]
                target.replace(bound(this=target.this.copy(), expression=target.expression.copy()))
                proposals.append(make_candidate(fixed, "bound", "Match an explicit threshold", 0))

    predicates = _conditions(tree)
    for key, predicate in predicates.items():
        if _literal_support(predicate, question) is not False:
            continue
        fixed = tree.copy()
        kept = [p.copy() for k, p in predicates.items() if k != key]
        fixed.set("where", exp.Where(this=exp.and_(*kept)) if kept else None)
        proposals.append(make_candidate(fixed, "filter", "Audit an unsupported condition", 0))
    return [proposal.sql for proposal in proposals if proposal is not None]
