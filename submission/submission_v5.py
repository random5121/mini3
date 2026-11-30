"""V4 plus evidence-based selection for empty public results."""

import json
from functools import lru_cache
from pathlib import Path

from submission_v4 import RepairAgentV4
from sql_repair_v2.agent import hint_candidates
from sql_repair_v2.common import sql_key
from sql_repair_v5 import challenge_candidates, evidence


class RepairAgentV5(RepairAgentV4):
    def __init__(self, challenge=True):
        super().__init__()
        self.challenge = challenge
        self.incumbent = None
        self.trials = []

    def act(self, observation):
        if self.incumbent is None:
            action = super().act(observation)
            if action["tool"] != "submit" or observation["example"]["row_count"] != 0:
                return action
            self.incumbent = action["sql"]

        checks = {e["sql"]: e["observation"] for e in observation["history"] if e["tool"] == "check"}
        passed = [sql for sql, fb in checks.items() if fb.get("ok") and fb.get("matches_example")]
        if self.incumbent not in passed:
            return {"tool": "submit", "sql": self.incumbent}
        question = observation["task"]["question"]
        headers = observation["example"]["columns"]
        best = self.incumbent
        best_score = evidence(best, question, headers)
        if best_score is None:
            return {"tool": "submit", "sql": best}
        for sql in passed:
            if sql != self.incumbent:
                score = evidence(sql, question, headers)
                if score is not None and score > best_score:
                    best, best_score = sql, score

        baseline = {observation["issue_sql"], *(hint_candidates(observation["history"]) or [])}
        if (self.challenge and len(self.trials) < 2 and observation["remaining"] > 0
                and len(checks.keys() - baseline) < self.config.max_repair_checks):
            seen = {sql_key(sql) for sql in checks}
            options = []
            for sql in challenge_candidates(best, checks[best], observation):
                if sql_key(sql) in seen:
                    continue
                score = evidence(sql, question, headers)
                if score is not None and score > best_score:
                    options.append((sql, score))
            if options:
                trial = max(options, key=lambda pair: pair[1])[0]
                self.trials.append(trial)
                return {"tool": "check", "sql": trial}
        return {"tool": "submit", "sql": best}


@lru_cache(maxsize=8)
def _challenge_enabled(checkpoint):
    options = json.loads(Path(checkpoint).read_text(encoding="utf8"))
    if not isinstance(options, dict) or set(options) != {"challenge"} or type(options["challenge"]) is not bool:
        raise ValueError("V5 config requires a boolean challenge switch")
    return options["challenge"]


def create_agent(checkpoint=None):
    return RepairAgentV5(_challenge_enabled(checkpoint) if checkpoint else True)
