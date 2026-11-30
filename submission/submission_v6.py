"""Run the V5 policy to completion, then attempt unresolved queries using schema keys."""

from submission_v5 import RepairAgentV5
from sql_repair_v6 import Relations, fk_candidates


class FailureRepairAgent(RepairAgentV5):
    def __init__(self):
        super().__init__()
        self.original_choice = None
        self.queue = None

    def act(self, observation):
        if self.original_choice is None:
            action = super().act(observation)
            if action["tool"] != "submit":
                return action
            if any(e["tool"] == "check" and e["observation"].get("matches_example")
                   for e in observation["history"]):
                return action
            self.original_choice = action["sql"]
        checks = {e["sql"]: e["observation"] for e in observation["history"] if e["tool"] == "check"}
        if self.original_choice in checks and checks[self.original_choice].get("matches_example"):
            return {"tool": "submit", "sql": self.original_choice}
        for sql, feedback in checks.items():
            if feedback.get("matches_example"):
                return {"tool": "submit", "sql": sql}
        fallback = {"tool": "submit", "sql": self.original_choice}
        if not observation["remaining"]:
            return fallback
        if self.queue is None:
            schema = next((e["observation"] for e in observation["history"] if e["tool"] == "schema"), None)
            if schema is None:
                return {"tool": "schema"} if observation["remaining"] >= 2 else fallback
            self.queue = fk_candidates(observation, Relations(schema))
        for sql in self.queue:
            if sql not in checks:
                return {"tool": "check", "sql": sql}
        return fallback


def create_agent(checkpoint=None):
    return FailureRepairAgent()
