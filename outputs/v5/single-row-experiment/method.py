"""Evaluate one fixed extension: rerank checked matches on one-row examples."""

from submission_v5 import RepairAgentV5
from sql_repair_v5 import evidence


class SingleRowAgent(RepairAgentV5):
    def act(self, observation):
        action = super().act(observation)
        if action["tool"] != "submit" or observation["example"]["row_count"] != 1:
            return action
        candidates = [e["sql"] for e in observation["history"] if e["tool"] == "check"
                      and e["observation"]["matches_example"]]
        selected = action["sql"]
        if len(candidates) < 2 or selected not in candidates:
            return action
        args = (observation["task"]["question"], observation["example"]["columns"])
        best_score = evidence(selected, *args)
        if best_score is None:
            return action
        for sql in candidates:
            score = evidence(sql, *args)
            if score is not None and score > best_score:
                selected, best_score = sql, score
        return {"tool": "submit", "sql": selected}


def create_agent(checkpoint=None):
    return SingleRowAgent()
