"""Verify the stored spelling of a question-grounded text filter on the public DB."""

from difflib import SequenceMatcher
import re

from sqlglot import exp
from sql_repair_v2.common import parse_select
from sql_repair_v7 import _simple_sql, words


def _quality(a, b):
    a, b = a.casefold().strip(), b.casefold().strip()
    if a == b:
        return 1.0
    if (len(a) >= 4 and (b.startswith(a + " ") or a.startswith(b + " "))):
        return .88
    if len(a) >= 5 and len(b) >= 5 and a[:4] == b[:4]:
        return SequenceMatcher(None, a, b).ratio()
    return 0


def _probe(sql, observation):
    tree = parse_select(sql)
    if tree is None or not tree.args.get("where"):
        return None
    tables = {t.alias_or_name.casefold(): t.name for t in tree.find_all(exp.Table)}
    terms = words(observation["task"]["question"])
    for i, eq in enumerate(tree.args["where"].find_all(exp.EQ)):
        col, val = eq.this, eq.expression
        if not isinstance(col, exp.Column) or not isinstance(val, exp.Literal) or not val.is_string:
            continue
        literal = val.this.strip()
        if not (2 <= len(literal) <= 80 and words(literal) & terms):
            continue
        owner = tables.get(col.table.casefold()) if col.table else next(iter(tables.values()), None)
        if not owner or (not col.table and len(tables) != 1):
            continue
        prefix = re.match(r"[^%_\W]+", literal, re.UNICODE)
        if not prefix:
            continue
        field = exp.column(col.name, quoted=True)
        table = exp.Table(this=exp.to_identifier(owner, quoted=True))
        pattern = exp.Literal.string(prefix[0][:4].lower() + "%")
        query = (exp.select(field.copy()).distinct().from_(table)
                 .where(exp.Like(this=exp.Lower(this=field.copy()), expression=pattern))
                 .order_by(field.copy()).limit(9))
        return tree, i, literal, query.sql(dialect="sqlite")
    return None


def _repair(probe, feedback):
    if not feedback.get("ok") or feedback.get("truncated"):
        return None
    tree, index, literal, _ = probe
    values = {row[0] for row in feedback["rows"] if len(row) == 1 and isinstance(row[0], str)}
    if literal in values:
        return None
    ranked = sorted(((_quality(literal, s), s) for s in values), reverse=True)
    if (not ranked or ranked[0][0] < .79
            or (len(ranked) > 1 and ranked[0][0] - ranked[1][0] < .08)):
        return None
    fixed = tree.copy()
    list(fixed.args["where"].find_all(exp.EQ))[index].set("expression", exp.Literal.string(ranked[0][1]))
    return _simple_sql(fixed)


class ValueGroundingAgent:
    def __init__(self, base):
        self.base = base
        self.selected = None
        self.probe = None

    def act(self, observation):
        history = observation["history"]
        checks = {e["sql"]: e["observation"] for e in history if e["tool"] == "check"}
        if self.selected is None:
            action = self.base.act(observation)
            if action["tool"] != "submit":
                return action
            self.selected = action["sql"]
            fb = checks.get(self.selected, {})
            if observation["remaining"] >= 2 and (not fb.get("matches_example")
                    or fb.get("row_count") == 0 or fb.get("rows") in ([[0]], [[None]])):
                self.probe = _probe(self.selected, observation)
        fallback = {"tool": "submit", "sql": self.selected}
        if not self.probe:
            return fallback
        query = self.probe[-1]
        probe_event = next((e for e in history if e["tool"] == "execute" and e["sql"] == query), None)
        if probe_event is None:
            return {"tool": "execute", "sql": query} if observation["remaining"] else fallback
        sql = _repair(self.probe, probe_event["observation"])
        if sql is not None:
            if sql not in checks and observation["remaining"]:
                return {"tool": "check", "sql": sql}
            if checks.get(sql, {}).get("matches_example"):
                return {"tool": "submit", "sql": sql}
        return fallback
