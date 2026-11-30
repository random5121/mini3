"""Offline diagnostic: submit the kth checked alternative on empty examples."""

from pathlib import Path
from submission_v5 import RepairAgentV5


class AlternativeAgent(RepairAgentV5):
    def __init__(self, index):
        super().__init__()
        self.index = index

    def act(self, observation):
        action = super().act(observation)
        if action["tool"] == "submit" and observation["example"]["row_count"] == 0:
            others = [e["sql"] for e in observation["history"] if e["tool"] == "check"
                      and e["observation"]["matches_example"] and e["sql"] != action["sql"]]
            if self.index < len(others):
                return {"tool": "submit", "sql": others[self.index]}
        return action


def create_agent(checkpoint=None):
    return AlternativeAgent(int(Path(checkpoint).read_text(encoding="ascii")))
