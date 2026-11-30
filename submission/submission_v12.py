"""Transfer question-supported predicates between checked single-scope queries."""
import re

from sqlglot import exp
from sql_repair_v2.common import parse_select, MAX_SQL_BYTES
from sql_repair_v4 import _conditions
from submission_v11 import ProjectionAgent


def proposals(obs, checks):
    q = obs["task"]["question"]
    options = {}
    parsed = []
    for sql, feedback in checks.items():
        tree = parse_select(sql)
        if tree is None:
            continue
        aliases = {t.alias_or_name.lower(): t.name.lower() for t in tree.find_all(exp.Table)}
        parsed.append((tree, aliases, feedback))
    for base, aliases, feedback in parsed:
        if not feedback.get("ok"):
            continue
        for donor, owners, _ in parsed:
            if donor is base:
                continue
            for predicate in _conditions(donor).values():
                value = predicate.expression
                col = predicate.this
                if not isinstance(predicate, (exp.EQ, exp.NEQ, exp.GT, exp.GTE, exp.LT, exp.LTE)):
                    continue
                if not isinstance(value, exp.Literal) or not isinstance(col, exp.Column):
                    continue
                if not re.search(r"(?<!\w)" + re.escape(value.this) + r"(?!\w)", q, re.I):
                    continue
                owner = owners.get(col.table.lower()) if col.table else next(iter(owners.values()), None) if len(owners) == 1 else None
                targets = [alias for alias, table in aliases.items() if table == owner]
                if len(targets) != 1 or any(v.this == value.this for v in base.find_all(exp.Literal)):
                    continue
                fixed = predicate.copy()
                fixed.this.set("table", exp.to_identifier(targets[0], quoted=True))
                sql = base.where(fixed).sql(dialect="sqlite")
                if sql not in checks and len(sql.encode()) <= MAX_SQL_BYTES:
                    options[sql] = (feedback["columns"] == obs["example"]["columns"],
                                    feedback["row_count"] > obs["example"]["row_count"])
    return sorted(options, key=options.get, reverse=True)


class TransferAgent(ProjectionAgent):
    def act(self, obs):
        history = obs["history"]
        checks = {e["sql"]: e["observation"] for e in history if e["tool"] == "check"}
        if getattr(self, "attempt", None) in checks and checks[self.attempt].get("matches_example"):
            return {"tool": "submit", "sql": self.attempt}
        if (obs["remaining"] and not hasattr(self, "attempt")
                and any(e["tool"] == "repair_hint" for e in history) and len(checks) >= 2
                and not any(f.get("matches_example") for f in checks.values())):
            candidates = proposals(obs, checks)
            if candidates:
                self.attempt = candidates[0]
                return {"tool": "check", "sql": self.attempt}
        return super().act(obs)


def create_agent(checkpoint=None):
    return TransferAgent()
