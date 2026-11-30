"""Synthesize independent populations and grouped numeric filters from schema feedback."""
import json
import re
from pathlib import Path

from sqlglot import exp
from sql_repair_v3.rules import _header_expression
from sql_repair_v6 import Relations, _column
from sql_repair_v7 import _grouping, _predicates, _read_tree, words
from sql_repair_v8 import _canonical
from sql_repair_v2.agent import hint_candidates
from sql_result_alignment import result_edits
from sql_count_grain import grain_edit
from submission_v14 import CountsAgent


_SET = re.compile(r"\b(both\b.+?\band|but not|without|never|except|or)\b")
_AGG = re.compile(r"\b(average|mean|total|sum|maximum|minimum)\b")
_BOUND = re.compile(r"\b(at least|at most|above|below|over|under|greater than|more than|"
                    r"higher than|less than|lower than|fewer than|bigger than)\s+(-?\d+(?:\.\d+)?)\b")
_OPS = {"at least": exp.GTE, "at most": exp.LTE, "below": exp.LT, "under": exp.LT,
        "less than": exp.LT, "lower than": exp.LT, "fewer than": exp.LT}


def projections(labels, graph):
    for owner, cols in graph.columns.items():
        items = [_header_expression(label, {owner: cols}) for label in labels]
        if items and all(isinstance(item, exp.Column) for item in items):
            yield owner, items


def branch_evidence(phrase, graph, predicates):
    terms = words(phrase)
    result = []
    for table in graph.columns:
        shared = words(table) & terms
        filters = {p.sql(): p for t, p in predicates if t == table
                   and p.expression.this.casefold() in phrase}
        if shared or filters:
            score = 3 * len(shared) + 6 * len(filters) - len(words(table) - terms)
            result.append((score, table, list(filters.values())))
    return sorted(result, key=lambda x: (-x[0], x[1]))[:5]


def set_plans(question, labels, graph, trees):
    match = _SET.search(question)
    if not match:
        return
    kind = match[1]
    left = question[:match.start()]
    right = question[match.end():]
    if kind.startswith("both"):
        left = kind[4:-3]
        operation = exp.Intersect
    elif kind == "or":
        operation = exp.Union
    else:
        operation = exp.Except
    predicates = [p for tree in trees for p in _predicates(tree, graph, question)]
    first = branch_evidence(left, graph, predicates)
    second = branch_evidence(right, graph, predicates)
    for owner, cols in projections(labels, graph):
        def branch(table, filters):
            query = graph.joined(list(dict.fromkeys((owner, table))))
            if query is None:
                return None
            query = query.select(*(c.copy() for c in cols))
            return query.where(exp.and_(*(p.copy() for p in filters))) if filters else query

        lhs = [(0, owner, [])] if kind in {"never", "without", "except"} else first
        for a, t, filters in lhs:
            for b, u, other in second:
                if t == u and filters == other:
                    continue
                if operation == exp.Except and kind != "but not" and not words(owner) & words(left):
                    continue
                one, two = branch(t, filters), branch(u, other)
                if one is None or two is None:
                    continue
                score = a + b - len(list(one.find_all(exp.Join))) - len(list(two.find_all(exp.Join)))
                yield score, operation(this=one, expression=two, distinct=True)

    # A union may also project the same attributes directly from different
    # tables, without either population being reachable from the other.
    if operation == exp.Union:
        owners = dict(projections(labels, graph))
        for a, t, filters in first:
            for b, u, other in second:
                if t == u or t not in owners or u not in owners or filters or other:
                    continue
                one = graph.joined([t]).select(*owners[t])
                two = graph.joined([u]).select(*owners[u])
                yield a + b + 1, exp.Union(this=one, expression=two, distinct=True)


def grouped_plans(question, labels, graph, trees):
    cue = _AGG.search(question)
    bounds = list(_BOUND.finditer(question))
    if not cue or not bounds:
        return
    aggregate = {"mean": exp.Avg, "average": exp.Avg, "total": exp.Sum, "sum": exp.Sum,
                 "maximum": exp.Max, "minimum": exp.Min}[cue[1]]
    metric_words = words(question[cue.end():bounds[0].start()].split(" for ")[0])
    refs = {c.name.lower() for tree in trees for c in tree.find_all(exp.Column)}
    for owner, cols in projections(labels, graph):
        for table, fields in graph.columns.items():
            base = graph.joined(list(dict.fromkeys((owner, table))))
            if base is None:
                continue
            for field in sorted(fields):
                overlap = metric_words & words(field)
                if not overlap:
                    continue
                metric = aggregate(this=_column(table, field))
                tests = [_OPS.get(m[1], exp.GT)(this=metric.copy(), expression=exp.Literal.number(m[2]))
                         for m in bounds]
                connect = exp.or_ if any(" or " in question[x.end():y.start()+1]
                                         for x, y in zip(bounds, bounds[1:])) else exp.and_
                query = base.select(*cols).group_by(*(c.copy() for c in cols)).having(connect(*tests))
                if re.search(r"\b(descending|ascending)\b", question):
                    desc = "descending" in question
                    query = query.order_by(exp.Ordered(this=metric, desc=desc, nulls_first=not desc))
                score = 4 * len(overlap) + (field in refs) + (table == owner)
                yield score, query


class PopulationAgent(CountsAgent):
    def __init__(self, families):
        super().__init__()
        self.families = families
        self.trials = None

    def act(self, obs):
        if "alignment" in self.families:
            history = obs["history"]
            if history and history[-1]["tool"] == "check":
                last = history[-1]
                if last["sql"] == getattr(self, "aligned", None) and last["observation"].get("matches_example"):
                    return {"tool": "submit", "sql": self.aligned}
                if (obs["remaining"] and last["sql"] != getattr(self, "aligned", None)
                        and not any(e["tool"] == "check" and e["observation"].get("matches_example")
                                    for e in history)):
                    seen = {e["sql"] for e in history if e["tool"] == "check"}
                    for sql in result_edits(last["sql"], last["observation"], obs["example"], obs["ordered"]):
                        if sql not in seen and len(sql.encode()) <= 16000:
                            self.aligned = sql
                            return {"tool": "check", "sql": sql}
        question = obs["task"]["question"].casefold()
        grouped = "grouped" in self.families and _AGG.search(question) and _BOUND.search(question)
        sets = "sets" in self.families and not obs["ordered"] and _SET.search(question)
        if not (grouped or sets):
            return super().act(obs)
        history = obs["history"]
        checks = {e["sql"]: e["observation"] for e in history if e["tool"] == "check"}
        for sql in self.trials or ():
            if checks.get(sql, {}).get("matches_example"):
                return {"tool": "submit", "sql": sql}
        hints = hint_candidates(history)
        if (obs["remaining"] and hints is not None and set(hints) <= checks.keys()
                and not any(f.get("matches_example") for f in checks.values())):
            schema = next((e["observation"] for e in history if e["tool"] == "schema"), None)
            if schema is None and obs["remaining"] >= 2:
                return {"tool": "schema"}
            if schema and self.trials is None:
                graph = Relations(schema)
                trees = [t for sql in checks if (t := _read_tree(sql)) is not None]
                args = (question, obs["example"]["columns"], graph, trees)
                plans = list(grouped_plans(*args)) if grouped else []
                if sets:
                    plans.extend(set_plans(*args))
                seen = {_canonical(sql) for sql in checks}
                self.trials = []
                for _, sql in sorted((-score, plan.sql(dialect="sqlite")) for score, plan in plans):
                    key = _canonical(sql)
                    if key not in seen and len(sql.encode()) <= 16000:
                        self.trials.append(sql)
                        seen.add(key)
                    if len(self.trials) == 2:
                        break
            for sql in self.trials or ():
                if sql not in checks:
                    return {"tool": "check", "sql": sql}
        return super().act(obs)


def text_comparison(sql, question):
    """Resolve case ambiguity when names in the question are used as filters."""
    if re.search(r"\b(case.sensitive|lowercase|uppercase|capitalized)\b", question):
        return None
    tree = _read_tree(sql)
    if not isinstance(tree, (exp.Select, exp.SetOperation)):
        return None
    changed = False
    for pred in tree.find_all(exp.EQ, exp.NEQ):
        val = pred.expression
        if not (isinstance(pred.this, exp.Column) and isinstance(val, exp.Literal)
                and val.is_string and re.search("[a-z]", val.this, re.I)
                and re.search(r"(?<!\w)" + re.escape(val.this) + r"s?(?!\w)", question, re.I)):
            continue
        pred.set("this", exp.Collate(this=pred.this.copy(), expression=exp.Var(this="NOCASE")))
        changed = True
    return tree.sql(dialect="sqlite") if changed else None


class FinalReview:
    def __init__(self, base, families):
        self.base = base
        self.families = families
        self.chosen = None

    def act(self, obs):
        if self.chosen is None:
            action = self.base.act(obs)
            if action["tool"] != "submit":
                return action
            self.chosen = action
        sql = self.chosen["sql"]
        q = obs["task"]["question"].casefold()
        history = obs["history"]
        checks = {e["sql"]: e["observation"] for e in history if e["tool"] == "check"}
        if ("case" in self.families and "'" in sql and obs["example"]["rows"] in ([], [[0]], [[None]])
                and checks.get(sql, {}).get("matches_example")):
            candidate = text_comparison(sql, q)
            if candidate and checks.get(candidate, {}).get("matches_example"):
                return {"tool": "submit", "sql": candidate}
            if candidate and candidate not in checks and obs["remaining"] and len(candidate.encode()) <= 16000:
                return {"tool": "check", "sql": candidate}
        if "grain" not in self.families or "join" not in sql.lower() or not (_grouping(q) or _AGG.search(q)):
            return self.chosen
        schema = next((e["observation"] for e in history if e["tool"] == "schema"), None)
        if schema is None:
            return {"tool": "schema"} if obs["remaining"] >= 2 else self.chosen
        for candidate in grain_edit(sql, q, schema):
            if checks.get(candidate, {}).get("matches_example"):
                return {"tool": "submit", "sql": candidate}
            if candidate not in checks and obs["remaining"] and len(candidate.encode()) <= 16000:
                return {"tool": "check", "sql": candidate}
        return self.chosen


def create_agent(checkpoint=None):
    families = json.loads(Path(checkpoint).read_text(encoding="utf8")) if checkpoint else ["sets", "grouped", "alignment", "grain", "case"]
    if not isinstance(families, list) or set(families) - {"sets", "grouped", "alignment", "grain", "case"}:
        raise ValueError("Expected a list of enabled repair families")
    base = PopulationAgent(families)
    return FinalReview(base, families) if {"case", "grain"}.intersection(families) else base
