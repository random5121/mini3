"""Candidates derived from checked SQL, the question and the public example."""

import re

from sqlglot import exp

from sql_repair_v2.common import make_candidate, parse_select


_UNIQUE = re.compile(
    r"\b(?:distinct|different|unique|once)\b|\b(?:without|no)\s+duplicates?\b", re.I
)


def _expression_names(projection, actual_name):
    """Match output aliases, plain column names and simple aggregate headers."""
    names = {actual_name}
    node = projection.unalias()
    if projection.alias:
        names.add(projection.alias.casefold())
    if isinstance(node, exp.Column):
        names.add(node.name.casefold())
    if isinstance(node, exp.AggFunc) and isinstance(node.this, (exp.Column, exp.Star)):
        aggregate = node.copy()
        if isinstance(aggregate.this, exp.Column):
            aggregate.set("this", exp.column(aggregate.this.name))
        names.add(aggregate.sql(dialect="sqlite").casefold())
    return names


def _align_projection(tree, actual, expected):
    projections = tree.expressions
    if (not expected or len(actual) != len(projections) or len(expected) > len(actual)
            or any(item.is_star for item in projections)):
        return None
    names = [_expression_names(item, name.casefold()) for item, name in zip(projections, actual)]
    indices = []
    for name in expected:
        matches = [i for i, choices in enumerate(names) if name.casefold() in choices]
        if len(matches) != 1 or matches[0] in indices:
            return None
        indices.append(matches[0])
    if indices == list(range(len(projections))):
        return None

    fixed = tree.copy()
    removed = {item.alias.casefold(): item.unalias() for i, item in enumerate(projections)
               if i not in indices and item.alias}
    # Numeric ORDER/GROUP positions would refer to a different SELECT list.
    for clause_name in ("order", "group"):
        clause = fixed.args.get(clause_name)
        if clause is None:
            continue
        for item in clause.expressions:
            term = item.this if isinstance(item, exp.Ordered) else item
            if term.unnest().is_int:
                return None
            if (isinstance(item, exp.Ordered) and isinstance(term, exp.Column)
                    and not term.table and term.name.casefold() in removed):
                item.set("this", removed[term.name.casefold()].copy())
    # SQLite also accepts output aliases in other clauses. Leave a query alone
    # if removing an alias would leave one of those references unresolved.
    clauses = [fixed.args.get(key) for key in ("order", "group", "having", "where")]
    clauses.extend(fixed.args.get("joins") or [])
    for clause in clauses:
        if clause and any(not col.table and col.name.casefold() in removed
                          for col in clause.find_all(exp.Column)):
            return None
    fixed.set("expressions", [fixed.expressions[i] for i in indices])
    return make_candidate(fixed, "projection", "Align returned columns with the public example", 97)


def _case_candidates(tree, question):
    where = tree.args.get("where")
    if where is None:
        return
    for index, comparison in enumerate(where.find_all(exp.EQ)):
        left, right = comparison.this, comparison.expression
        if isinstance(left, exp.Column) and isinstance(right, exp.Literal):
            column_arg, literal = "this", right
        elif isinstance(right, exp.Column) and isinstance(left, exp.Literal):
            column_arg, literal = "expression", left
        else:
            continue
        value = literal.this
        if (not literal.is_string or not re.search("[a-zA-Z]", value)
                or not re.search(r"(?<!\w)" + re.escape(value) + r"(?!\w)", question, re.I)):
            continue
        fixed = tree.copy()
        target = list(fixed.args["where"].find_all(exp.EQ))[index]
        target.set(column_arg, exp.Collate(this=target.args[column_arg].copy(),
                                           expression=exp.Var(this="NOCASE")))
        yield make_candidate(fixed, "text_case", "Compare the text named in the question ignoring case", 65)


def generate(sql, question, feedback, example, config):
    if not feedback.get("ok") or feedback.get("matches_example"):
        return []
    tree = parse_select(sql)
    if tree is None:
        return []
    candidates = []
    if config.projection:
        candidates.append(_align_projection(tree, feedback.get("columns", []),
                                            example.get("columns", [])))
    if config.remove_distinct and tree.args.get("distinct") and not _UNIQUE.search(question):
        fixed = tree.copy()
        fixed.set("distinct", None)
        priority = 87 if feedback["row_count"] < example["row_count"] else 58
        candidates.append(make_candidate(fixed, "remove_distinct",
                                         "Question permits repeated output rows", priority))
    if config.text_case:
        candidates.extend(_case_candidates(tree, question))
    return [candidate for candidate in candidates if candidate is not None]
