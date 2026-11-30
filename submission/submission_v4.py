"""V3 with independently switchable joint repairs and empty-result selection."""

import json
from functools import lru_cache
from pathlib import Path

from submission_v3 import JoinAndProjectionAgent
from sql_repair_v2.agent import RepairConfig
from sql_repair_v4 import joint_repairs, select_empty_result


class RepairAgentV4(JoinAndProjectionAgent):
    def __init__(self, joint=True, rerank=True):
        super().__init__(RepairConfig())
        self.joint = joint
        self.rerank = rerank

    def explain_candidates(self, observation):
        proposals = super().explain_candidates(observation)
        if self.joint:
            schema = next((e["observation"] for e in observation["history"]
                           if e["tool"] == "schema"), None)
            if schema is not None:
                proposals = joint_repairs(observation, schema) + proposals
        return proposals

    def act(self, observation):
        action = super().act(observation)
        if (self.rerank and action["tool"] == "submit"
                and observation["example"]["row_count"] == 0):
            return {"tool": "submit", "sql": select_empty_result(observation, action["sql"])}
        return action


@lru_cache(maxsize=8)
def _options(checkpoint):
    values = json.loads(Path(checkpoint).read_text(encoding="utf8"))
    if (not isinstance(values, dict) or set(values) - {"joint", "rerank"}
            or any(type(value) is not bool for value in values.values())):
        raise ValueError("V4 config accepts boolean joint and rerank switches")
    return values


def create_agent(checkpoint=None):
    return RepairAgentV4(**(_options(checkpoint) if checkpoint else {}))
