"""Collect checked alternatives and compare them with a train-only linear ranker."""

import json
from functools import lru_cache
from pathlib import Path

from submission_v7 import SchemaRepairAgent
from sql_repair_v2.common import parse_select
from sql_repair_v8 import features, hypotheses
from sql_values_v8 import ValueGroundingAgent
from sql_intent_v8 import IntentAgent
from sql_shapes_v8 import ShapeAgent


class RankedAgent(SchemaRepairAgent):
    def __init__(self, model, explore_index=None):
        super().__init__()
        self.model = model
        self.explore_index = explore_index
        self.baseline = None
        self.options = None
        self.pool = []

    def act(self, observation):
        if self.baseline is None:
            action = super().act(observation)
            if action["tool"] != "submit":
                return action
            self.baseline = action["sql"]
        history = observation["history"]
        checks = {e["sql"]: e["observation"] for e in history if e["tool"] == "check"}
        if self.options is None:
            schema = next((e["observation"] for e in history if e["tool"] == "schema"), None)
            if schema is None and observation["remaining"] >= 2 and parse_select(self.baseline) is not None:
                return {"tool": "schema"}
            self.options = hypotheses(self.baseline, observation, schema or [])[:min(3, observation["remaining"])]
        passed = [sql for sql in dict.fromkeys([self.baseline, *checks])
                  if checks.get(sql, {}).get("matches_example")]
        if self.explore_index is None:
            # Score once per decision. A checked baseline wins ties; the margin
            # raises its score only after it actually matches the public example.
            def utility(sql):
                f = features(sql, self.baseline, observation)
                score = sum(v * self.model["weights"].get(k, 0) for k, v in f.items())
                return score + (self.model["margin"] if sql == self.baseline and sql in passed else 0)

            available = passed + [sql for sql in self.options if sql not in checks and observation["remaining"]]
            if not available:
                return {"tool": "submit", "sql": self.baseline}
            best = max(available, key=utility)
            return {"tool": "submit" if best in passed else "check", "sql": best}
        for sql in self.options:
            if sql not in checks and observation["remaining"]:
                return {"tool": "check", "sql": sql}
        self.pool = passed
        choice = self.baseline
        if self.pool:
            choice = self.pool[min(self.explore_index, len(self.pool) - 1)]
        return {"tool": "submit", "sql": choice}


@lru_cache(maxsize=4)
def _load(path):
    return json.loads(path.read_text(encoding="utf8"))


def create_agent(checkpoint=None):
    options = _load(Path(checkpoint)) if checkpoint else {"mode": "combined"}
    mode = options["mode"]
    if mode in ("shape", "shape-search", "shape-select"):
        return ShapeAgent(_load(Path(__file__).with_name("shapes-v8.json")), options.get("margin", 1.5),
                          search=mode != "shape-select", rerank=mode != "shape-search")
    if mode == "values":
        return ValueGroundingAgent(SchemaRepairAgent())
    if mode in ("intent", "intent-values"):
        intent = IntentAgent(SchemaRepairAgent())
        return ValueGroundingAgent(intent) if mode == "intent-values" else intent
    if mode not in ("combined", "rank"):
        raise ValueError("Unknown V8 experiment mode")
    model = _load(Path(__file__).with_name("ranker-v8.json"))
    agent = RankedAgent(model)
    return ValueGroundingAgent(agent) if mode == "combined" else agent
