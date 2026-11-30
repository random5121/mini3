"""Budget-aware controller; runtime inputs come only from tool observations."""

from dataclasses import asdict, dataclass
from functools import lru_cache
import json
from pathlib import Path

from sql_repair_v2 import aggregation_rules, duplicate_rules, example_rules, negation_rules, schema_rules
from sql_repair_v2.common import MAX_SQL_BYTES, parse_select, sql_key

SCHEMA_RULES = {"schema": schema_rules, "aggregation": aggregation_rules,
                "duplicates": duplicate_rules, "negation": negation_rules}
EXAMPLE_RULES = ("projection", "remove_distinct", "text_case")


@dataclass(frozen=True)
class RepairConfig:
    schema: bool = True
    aggregation: bool = True
    duplicates: bool = True
    negation: bool = True
    repair_on_public_match: bool = False
    max_repair_checks: int = 5
    projection: bool = True
    remove_distinct: bool = True
    text_case: bool = True


@lru_cache(maxsize=16)
def load_config(checkpoint=None):
    if checkpoint is None:
        return RepairConfig()
    values = json.loads(Path(checkpoint).read_text(encoding="utf-8"))
    if not isinstance(values, dict):
        raise ValueError("Repair config must be a JSON object")
    defaults = asdict(RepairConfig())
    unknown = set(values) - set(defaults)
    if unknown:
        raise ValueError("Unknown repair config keys: " + ", ".join(sorted(unknown)))
    # Full checkpoints exported by the original v2 ablation runner describe
    # only its four rule families. Preserve their recorded behavior on replay.
    if SCHEMA_RULES.keys() <= values.keys() and values.keys().isdisjoint(EXAMPLE_RULES):
        values.update(dict.fromkeys(EXAMPLE_RULES, False))
    for key, value in values.items():
        if key == "max_repair_checks":
            if type(value) is not int or not 0 <= value <= 5:
                raise ValueError("max_repair_checks must be an integer from 0 to 5")
        elif type(value) is not bool:
            raise ValueError(key + " must be true or false")
    return RepairConfig(**values)


def hint_candidates(history):
    event = next((item for item in history if item["tool"] == "repair_hint"), None)
    if event is None:
        return None
    result = []
    seen = set()
    for sql in event["observation"]:
        if (isinstance(sql, str) and sql.strip() and sql not in seen
                and len(sql.encode("utf-8")) <= MAX_SQL_BYTES):
            result.append(sql)
            seen.add(sql)
    return result


class StructuralRepairAgent:
    def __init__(self, config=None):
        self.config = config if config is not None else RepairConfig()

    def explain_candidates(self, observation):
        """Return deterministic proposals and evidence, without executing SQL.

        Used by act() and the local experiment report. Newly checked repairs
        become input for the next step, permitting e.g. JOIN then DISTINCT.
        """
        history = observation["history"]
        schema_event = next((item for item in history if item["tool"] == "schema"), None)
        checked = {item["sql"]: item["observation"] for item in history
                   if item["tool"] == "check"}
        already_checked = {sql_key(sql) for sql in checked}
        sources = list(dict.fromkeys((hint_candidates(history) or [])
                                     + [observation["issue_sql"]] + list(checked)))
        question, example = observation["task"]["question"], observation["example"]
        use_example = any(getattr(self.config, family) for family in EXAMPLE_RULES)
        proposals = {}
        for source in sources:
            feedback = checked.get(source, {})
            candidates = []
            if use_example:
                candidates.extend(example_rules.generate(source, question, feedback, example, self.config))
            if schema_event is not None:
                for family, module in SCHEMA_RULES.items():
                    if getattr(self.config, family):
                        candidates.extend(module.generate(source, question, schema_event["observation"],
                                                          feedback, example))
            for candidate in candidates:
                if candidate is None:
                    continue
                key = sql_key(candidate.sql)
                if key in already_checked:
                    continue
                if key not in proposals or candidate.priority > proposals[key].priority:
                    proposals[key] = candidate
        # Python's stable sort preserves source/family order on equal evidence.
        return sorted(proposals.values(), key=lambda candidate: -candidate.priority)

    def act(self, observation):
        original = observation["issue_sql"]
        history = observation["history"]
        remaining = observation["remaining"]
        checked = {item["sql"]: item["observation"] for item in history
                   if item["tool"] == "check"}

        if original not in checked:
            return {"tool": "check" if remaining else "submit", "sql": original}
        hints = hint_candidates(history)
        if hints is None:
            if remaining:
                return {"tool": "repair_hint"}
            return {"tool": "submit", "sql": original}
        if remaining:
            for sql in hints:
                if sql not in checked:
                    return {"tool": "check", "sql": sql}

        def matches(sql):
            feedback = checked.get(sql, {})
            return bool(feedback.get("ok") and feedback.get("matches_example"))

        baseline = next((sql for sql in hints if matches(sql)), original)
        baseline_sqls = set(hints) | {original}
        repairs = [sql for sql in checked if sql not in baseline_sqls]
        passing_repairs = [sql for sql in repairs if matches(sql)]
        # Keep the first passing repair: later transformations cannot silently
        # replace it solely because they were generated more recently.
        selected = passing_repairs[0] if passing_repairs else baseline
        eligible = self.config.repair_on_public_match or not matches(baseline)
        if not eligible or self.config.max_repair_checks == 0:
            return {"tool": "submit", "sql": baseline}
        if passing_repairs or not remaining or len(repairs) >= self.config.max_repair_checks:
            return {"tool": "submit", "sql": selected}

        proposals = self.explain_candidates(observation)
        if proposals:
            return {"tool": "check", "sql": proposals[0].sql}
        if (remaining >= 2 and not any(event["tool"] == "schema" for event in history)
                and any(getattr(self.config, family) for family in SCHEMA_RULES)
                and any(parse_select(sql) is not None for sql in checked)):
            return {"tool": "schema"}
        return {"tool": "submit", "sql": selected}
