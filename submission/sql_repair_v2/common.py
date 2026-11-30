"""Small shared AST helpers. This module never opens benchmark data."""

from dataclasses import dataclass

import sqlglot
from sqlglot import exp
from sqlglot.errors import ParseError, TokenError

MAX_SQL_BYTES = 16_000


@dataclass(frozen=True)
class RepairCandidate:
    sql: str
    family: str
    reason: str
    priority: int


def parse_select(sql):
    """Restrict input rules to a simple SELECT with one query scope.

    Avoid binding columns from nested queries, CTEs, unions or derived tables
    to the wrong scope. Individual rules may impose tighter constraints.
    """
    try:
        trees = sqlglot.parse(sql, read="sqlite")
    except (ParseError, TokenError, RecursionError, ValueError):
        return None
    if len(trees) != 1 or not isinstance(trees[0], exp.Select):
        return None
    tree = trees[0]
    if tree.args.get("with") or tree.args.get("with_"):
        return None
    if any(node is not tree for node in tree.find_all(exp.Select)):
        return None
    if tree.find(exp.Subquery) or tree.find(exp.SetOperation):
        return None
    return tree


def make_candidate(tree, family, reason, priority):
    """Serialize an AST as a single read-only query; execution is still required."""
    sql = tree.sql(dialect="sqlite")
    if not sql.strip() or len(sql.encode("utf-8")) > MAX_SQL_BYTES:
        return None
    try:
        trees = sqlglot.parse(sql, read="sqlite")
    except (ParseError, TokenError, RecursionError, ValueError):
        return None
    if len(trees) != 1 or not isinstance(trees[0], (exp.Select, exp.SetOperation)):
        return None
    forbidden = (exp.Insert, exp.Update, exp.Delete, exp.Create, exp.Drop,
                 exp.Command, exp.Into)
    if any(isinstance(node, forbidden) for node in trees[0].walk()):
        return None
    return RepairCandidate(sql, family, reason, priority)


def sql_key(sql):
    """Ignore SQL formatting while preserving literals and semantic modifiers."""
    try:
        trees = sqlglot.parse(sql, read="sqlite")
        if len(trees) == 1 and trees[0] is not None:
            return trees[0].sql(dialect="sqlite")
    except (ParseError, TokenError, RecursionError, ValueError):
        pass
    return sql
