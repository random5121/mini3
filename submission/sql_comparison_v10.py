"""Build a scalar comparison against the average or extreme of a population."""

import re

from sqlglot import exp
from sql_repair_v2.common import MAX_SQL_BYTES
from sql_repair_v3.rules import _header_expression
from sql_repair_v6 import Relations, _column
from sql_repair_v7 import _predicates, words


_CUE = re.compile(r"\b(older|younger|higher|lower|greater|less|more|larger|smaller|"
                  r"above|below)\b(?:\s+than)?\s+(?:the\s+)?"
                  r"(average|mean|every|all)\b", re.I)


def comparison_cue(question):
    return _CUE.search(question)


def comparison_candidates(obs, schema, trees, cue):
    question = obs["task"]["question"]
    if obs["ordered"]:
        return []
    less = cue[1].lower() in {"younger", "lower", "less", "smaller", "below"}
    mean = cue[2].lower() in {"average", "mean"}
    op = exp.LT if less else exp.GT
    agg = exp.Avg if mean else exp.Min if less else exp.Max
    graph = Relations(schema)
    refs = {c.name.lower() for tree in trees for c in tree.find_all(exp.Column)}
    source_tables = {t.name.lower() for tree in trees for t in tree.find_all(exp.Table)}
    preds = [p for tree in trees for p in _predicates(tree, graph, question)]
    scope = question[cue.end():].lower()
    proposals = []
    for table in schema:
        name = table["name"].lower()
        projections = [_header_expression(h, {name: graph.columns[name]}) for h in obs["example"]["columns"]]
        if not projections or any(p is None for p in projections):
            continue
        inner_filters = {p.sql(): p for t, p in preds if t == name and p.expression.this.lower() in scope}
        if not mean and not inner_filters:
            continue
        for column in table["columns"]:
            c = column["name"].lower()
            if column.get("pk"):
                continue
            overlap = words(c) & words(question)
            age = cue[1].lower() in {"older", "younger"} and "age" in words(c)
            if not age and not overlap:
                continue
            if not age and not re.search(r"INT|REAL|NUM|DEC|FLOAT|DOUBLE", column["type"], re.I):
                continue
            metric = _column(name, c)
            inner = graph.joined([name]).select(agg(this=metric.copy()))
            if inner_filters:
                inner = inner.where(exp.and_(*inner_filters.values()))
            outer = graph.joined([name]).select(*projections).where(
                op(this=metric, expression=inner.subquery()))
            groups = [p for p in projections if isinstance(p, exp.Column)]
            if groups and any(p.find(exp.AggFunc) for p in projections):
                outer = outer.group_by(*(k.copy() for k in groups))
            score = (8 * age + 3 * len(overlap) + len(words(name) & words(question))
                     + (name in source_tables) + (c in refs))
            sql = outer.sql(dialect="sqlite")
            if len(sql.encode("utf8")) <= MAX_SQL_BYTES:
                proposals.append((-score, sql))
    return [sql for _, sql in sorted(proposals)]
