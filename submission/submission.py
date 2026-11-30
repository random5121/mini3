"""First working baseline: check the draft and all distinct cached hints.

Only observations supplied by the official runner are used. The agent has no
model, database access, answer lookup, or state shared between tasks.
"""

MAX_SQL_BYTES = 16_000


def unique_candidates(suggestions):
    """Keep valid-sized SQL strings in hint order, removing exact duplicates.

    Keep SQL text intact: formatting or AST rewrites are outside this baseline.
    Syntax and execution errors are handled by the official check tool.
    """
    candidates = []
    seen = set()
    for sql in suggestions:
        if not isinstance(sql, str) or not sql.strip():
            continue
        if len(sql.encode("utf-8")) > MAX_SQL_BYTES or sql in seen:
            continue
        seen.add(sql)
        candidates.append(sql)
    return candidates


class HintRepairAgent:
    """Reconstruct task state from the causal tool history on each act call."""

    def act(self, observation):
        original = observation["issue_sql"]
        history = observation["history"]
        remaining = observation["remaining"]
        checked = {
            event["sql"]: event["observation"]
            for event in history
            if event["tool"] == "check"
        }

        # Preserve the exact original text to satisfy repair_hint's prerequisite.
        if original not in checked:
            if remaining > 0:
                return {"tool": "check", "sql": original}
            return {"tool": "submit", "sql": original}

        hint_event = next(
            (event for event in history if event["tool"] == "repair_hint"),
            None,
        )
        if hint_event is None:
            if remaining > 0:
                return {"tool": "repair_hint"}
            return {"tool": "submit", "sql": original}

        candidates = unique_candidates(hint_event["observation"])

        # Check every different hint, including when the draft already passed.
        # A hint equal to the original reuses its earlier check feedback.
        if remaining > 0:
            for sql in candidates:
                if sql not in checked:
                    return {"tool": "check", "sql": sql}

        # Hint order is a fixed baseline policy; only real tool feedback can
        # qualify a candidate. A public match is not a three-instance guarantee.
        for sql in candidates:
            feedback = checked.get(sql, {})
            if feedback.get("ok") and feedback.get("matches_example"):
                return {"tool": "submit", "sql": sql}

        return {"tool": "submit", "sql": original}


def create_agent(checkpoint=None):
    if checkpoint is not None:
        raise ValueError("This baseline has no checkpoint; omit --checkpoint.")
    return HintRepairAgent()
