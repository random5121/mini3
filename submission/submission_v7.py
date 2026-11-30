"""Allocate up to two checks to schema-driven synthesis and audit passing projections."""

from functools import lru_cache
import json
from pathlib import Path

from submission_v6 import FailureRepairAgent
from sql_repair_v2.agent import hint_candidates
from sql_repair_v2.common import parse_select, sql_key
from sql_repair_v5 import _projection_name
from sql_repair_v6 import Relations, fk_candidates
from sql_repair_v7 import audit_candidates, synthesis


class SchemaRepairAgent(FailureRepairAgent):
    def __init__(self, generate=True, audit=False, protected=True):
        super().__init__()
        self.generate = generate
        self.audit = audit
        self.protected = protected
        self.early = None
        self.selected = None
        self.review = None

    def early_options(self, observation, graph):
        rebuilt = synthesis(observation, graph, self.protected)
        paths = fk_candidates(observation, graph)
        return list(dict.fromkeys(rebuilt[:1] + paths[:1] + rebuilt[1:]))[:2]

    def act(self, observation):
        history = observation["history"]
        checks = {e["sql"]: e["observation"] for e in history if e["tool"] == "check"}
        schema = next((e["observation"] for e in history if e["tool"] == "schema"), None)
        remaining = observation["remaining"]
        if self.selected is None:
            hints = hint_candidates(history)
            if (self.generate and remaining and hints is not None and set(hints) <= checks.keys()
                    and not any(f.get("matches_example") for f in checks.values())):
                if self.protected and remaining >= 3 and not checks.keys() - {observation["issue_sql"], *hints}:
                    preferred = super().act(observation)
                    if preferred["tool"] != "submit":
                        return preferred
                if schema is None and remaining >= 2:
                    return {"tool": "schema"}
                if schema is not None and self.early is None:
                    graph = Relations(schema)
                    self.early = self.early_options(observation, graph)
                for sql in self.early or []:
                    if sql not in checks:
                        return {"tool": "check", "sql": sql}
            accepted = next((sql for sql in self.early or []
                             if checks.get(sql, {}).get("matches_example")), None)
            action = {"tool": "submit", "sql": accepted} if accepted else super().act(observation)
            if action["tool"] != "submit" or not self.audit:
                return action
            self.selected = action["sql"]
        chosen = {"tool": "submit", "sql": self.selected}
        if not checks.get(self.selected, {}).get("matches_example"):
            return chosen
        if self.review is None:
            tree = parse_select(self.selected)
            labels = observation["example"]["columns"]
            if (self.audit != "distinct" and tree is not None and schema is None and remaining >= 2
                    and len(labels) == len(tree.expressions)
                    and any(_projection_name(item) != h.casefold().replace(" ", "")
                            for item, h in zip(tree.expressions, labels))):
                return {"tool": "schema"}
            self.review = audit_candidates(self.selected, observation, schema, self.audit)
        by_key = {sql_key(sql): (sql, fb) for sql, fb in checks.items()}
        for sql in self.review:
            prior = by_key.get(sql_key(sql))
            if prior is not None:
                if prior[1].get("matches_example"):
                    return {"tool": "submit", "sql": prior[0]}
            elif remaining:
                return {"tool": "check", "sql": sql}
        return chosen


@lru_cache(maxsize=8)
def _options(checkpoint):
    options = json.loads(Path(checkpoint).read_text(encoding="utf8"))
    if (not isinstance(options, dict) or set(options) - {"generate", "audit", "protected"}
            or type(options.get("generate", True)) is not bool
            or type(options.get("protected", False)) is not bool
            or (type(options.get("audit", True)) is not bool and
                options["audit"] not in ("projection", "distinct"))):
        raise ValueError("generate accepts a boolean; audit accepts a boolean, projection or distinct")
    return options


def create_agent(checkpoint=None):
    return SchemaRepairAgent(**(_options(checkpoint) if checkpoint else {}))
