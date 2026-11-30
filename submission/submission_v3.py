"""Run v2 first, then try single-table queries and missing output columns."""

from sql_repair_v2.agent import StructuralRepairAgent, hint_candidates, load_config
from sql_repair_v2.common import parse_select
from sql_repair_v3.rules import generate_candidates


class JoinAndProjectionAgent(StructuralRepairAgent):
    def __init__(self, config):
        super().__init__(config)
        self.fallback_sql = None
        self.candidates = None

    def act(self, observation):
        history = observation["history"]
        remaining = observation["remaining"]
        if self.fallback_sql is None:
            action = super().act(observation)
            if action["tool"] != "submit" or not remaining:
                return action
            self.fallback_sql = action["sql"]

        checked = {event["sql"]: event["observation"] for event in history if event["tool"] == "check"}
        fallback = {"tool": "submit", "sql": self.fallback_sql}
        if checked.get(self.fallback_sql, {}).get("matches_example"):
            return fallback

        # Freeze the ordered proposals once. A failed v3 check must not restart
        # v2 or insert another transformation ahead of the next proposal.
        if self.candidates is not None:
            for sql in self.candidates:
                if checked.get(sql, {}).get("matches_example"):
                    return {"tool": "submit", "sql": sql}

        baseline = {observation["issue_sql"], *(hint_candidates(history) or [])}
        if not remaining or len(checked.keys() - baseline) >= self.config.max_repair_checks:
            return fallback
        if self.candidates is None:
            schema = next((e["observation"] for e in history if e["tool"] == "schema"), None)
            if schema is None:
                if remaining >= 2 and any(parse_select(sql) is not None for sql in checked):
                    return {"tool": "schema"}
                return fallback
            self.candidates = generate_candidates(observation, schema)
        for sql in self.candidates:
            if sql not in checked:
                return {"tool": "check", "sql": sql}
        return fallback


def create_agent(checkpoint=None):
    return JoinAndProjectionAgent(load_config(checkpoint))
