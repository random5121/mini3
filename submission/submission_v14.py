"""Compose independent count constraints on related tables using declared foreign keys."""
import re

from sqlglot import exp
from sql_patterns_v9 import _NUMBERS
from sql_repair_v3.rules import _header_expression
from sql_repair_v6 import Relations, _column
from sql_repair_v7 import words
from sql_repair_v2.agent import hint_candidates
from submission_v11 import ProjectionAgent


def clauses(question):
    text = re.sub(r"\b(" + "|".join(_NUMBERS) + r")\b", lambda m: str(_NUMBERS[m[0]]), question.lower())
    return list(re.finditer(r"\b(?:(at least|more than|at most|less than|exactly)\s+)?(\d+)\s+([a-z]+)\b", text))


def build(obs, schema, constraints):
    graph = Relations(schema)
    question = obs["task"]["question"].lower()
    for parent in schema:
        name = parent["name"].lower()
        if not words(name) & words(question):
            continue
        projections = [_header_expression(h, {name: graph.columns[name]}) for h in obs["example"]["columns"]]
        if not projections or any(p is None for p in projections):
            continue
        tests = []
        for constraint in constraints:
            possible = [(t["name"],fk) for t in schema if words(constraint[3]) & words(t["name"])
                        for fk in t.get("foreign_keys", []) if fk["table"].lower() == name and fk["to"]]
            if len(possible) != 1:
                break
            child, fk = possible[0]
            if child.lower() == name:
                break
            inner = graph.joined([child.lower()]).select(exp.Count(this=exp.Star())).where(
                _column(child, fk["from"]).eq(_column(name, fk["to"])))
            op = {"at least": exp.GTE, "more than": exp.GT, "at most": exp.LTE,
                  "less than": exp.LT}.get(constraint[1], exp.EQ)
            tests.append(op(this=inner.subquery(), expression=exp.Literal.number(constraint[2])))
        if len(tests) == len(constraints):
            connect = exp.or_ if re.search(r"\bor\b", question) else exp.and_
            return graph.joined([name]).select(*projections).where(connect(*tests)).sql(dialect="sqlite")


class CountsAgent(ProjectionAgent):
    def act(self, obs):
        constraints = clauses(obs["task"]["question"])
        if constraints and not obs["ordered"]:
            history = obs["history"]
            checks = {e["sql"]:e["observation"] for e in history if e["tool"] == "check"}
            hints = hint_candidates(history)
            if getattr(self, "candidate", None) in checks and checks[self.candidate]["matches_example"]:
                return {"tool":"submit", "sql":self.candidate}
            if (obs["remaining"] and hints is not None and set(hints) <= checks.keys()
                    and (len(constraints) >= 2 or not any(f["matches_example"] for f in checks.values()))):
                schema = next((e["observation"] for e in history if e["tool"] == "schema"), None)
                if schema is None and obs["remaining"] >= 2:
                    return {"tool":"schema"}
                if schema:
                    self.candidate = build(obs, schema, constraints)
                    if self.candidate and self.candidate not in checks and len(self.candidate.encode()) <= 16000:
                        return {"tool":"check", "sql":self.candidate}
        return super().act(obs)


def create_agent(checkpoint=None):
    return CountsAgent()
