"""Challenge a passing query on explicit set, frequency or universal language."""

import re

from sqlglot import exp
from sql_repair_v2.common import sql_key
from sql_repair_v6 import Relations
from sql_repair_v7 import _grouping, _read_tree, _simple_sql, synthesis, words
from sql_repair_v8 import _drop_leaf


def _intent(question):
    if re.search(r"\bboth\b", question, re.I):
        return "both"
    if _grouping(question) or re.search(r"\bmost (?:often|frequently)\b", question, re.I):
        return "frequency"
    if re.search(r"\b(older|younger|higher|lower|greater|less|more|smaller|larger).*?\bthan (?:all|every)\b", question, re.I):
        return "universal"
    return None


def _universal(tree):
    # SQLite uses the first row of a scalar subquery. A comparison to every
    # value needs its extreme, with the direction set by the outer operator.
    for i, op in enumerate(tree.walk()):
        if not isinstance(op, (exp.GT, exp.GTE, exp.LT, exp.LTE)):
            continue
        rhs = op.expression
        if not isinstance(rhs, exp.Subquery) or not isinstance(rhs.this, exp.Select):
            continue
        sub = rhs.this
        if len(sub.expressions) != 1 or not isinstance(sub.expressions[0], exp.Column):
            continue
        if any(sub.args.get(k) for k in ("limit", "offset", "group", "having")):
            continue
        fixed = tree.copy()
        target = list(fixed.walk())[i].expression.this
        func = exp.Max if isinstance(op, (exp.GT, exp.GTE)) else exp.Min
        target.set("expressions", [func(this=target.expressions[0].copy())])
        yield _simple_sql(fixed)


def proposals(selected, observation, schema, intent):
    tree = _read_tree(selected)
    if not isinstance(tree, exp.Select):
        return []
    question = observation["task"]["question"]
    alternatives = []
    if intent == "universal":
        alternatives.extend(_universal(tree))
    elif intent == "frequency":
        if not (tree.args.get("group") and tree.args.get("order")
                and tree.args["order"].find(exp.Count)):
            alternatives.extend(sql for sql in synthesis(observation, Relations(schema), True)
                                if "ORDER BY COUNT(*)" in sql.upper())
    elif intent == "both":
        # A plain IN/OR can match one side alone. A validated INTERSECT
        # compares membership at the output grain. Leave correct grouped
        # implementations eligible for a narrower redundant-join challenge.
        if not tree.args.get("having") and tree.find(exp.Intersect) is None:
            alternatives.extend(sql for sql in synthesis(observation, Relations(schema), True)
                                if " INTERSECT " in sql.upper())
    if tree.args.get("from") and not tree.find(exp.Subquery) and not tree.find(exp.CTE):
        all_tables = {t.name for t in tree.find_all(exp.Table)}
        for fixed in _drop_leaf(tree, schema):
            survivors = {t.name for t in fixed.find_all(exp.Table)}
            dropped = all_tables - survivors
            if len(dropped) != 1:
                continue
            retained = set().union(*(words(t) for t in survivors))
            lost_terms = words(next(iter(dropped))) - retained
            if not lost_terms & words(question):
                alternatives.append(_simple_sql(fixed))
    return list(dict.fromkeys(sql for sql in alternatives if sql and sql_key(sql) != sql_key(selected)))[:2]


class IntentAgent:
    def __init__(self, base):
        self.base = base
        self.selected = None
        self.options = None

    def act(self, observation):
        if self.selected is None:
            action = self.base.act(observation)
            if action["tool"] != "submit":
                return action
            self.selected = action["sql"]
        fallback = {"tool": "submit", "sql": self.selected}
        intent = _intent(observation["task"]["question"])
        if not intent:
            return fallback
        history = observation["history"]
        checked = {sql_key(e["sql"]): e for e in history if e["tool"] == "check"}
        if self.options is None:
            schema = next((e["observation"] for e in history if e["tool"] == "schema"), None)
            if schema is None and intent != "universal":
                if observation["remaining"] >= 2:
                    return {"tool": "schema"}
                return fallback
            self.options = proposals(self.selected, observation, schema or [], intent)
        for sql in self.options:
            prev = checked.get(sql_key(sql))
            if prev and prev["observation"].get("matches_example"):
                return {"tool": "submit", "sql": prev["sql"]}
            if prev is None and observation["remaining"]:
                return {"tool": "check", "sql": sql}
        return fallback
