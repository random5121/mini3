from dataclasses import replace
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

from sql_repair_v2.agent import RepairConfig, StructuralRepairAgent, load_config


def observation(history, remaining=8):
    return {"task": {"id": "synthetic", "question": "List different students"},
            "issue_sql": "SELECT s.name FROM students s JOIN enrolments e ON s.id=e.student_id",
            "history": history, "remaining": remaining,
            "example": {"rows": [["Ann"]], "row_count": 1}, "ordered": False}


def check(sql, passed=False, rows=None):
    return {"tool": "check", "sql": sql,
            "observation": {"ok": True, "matches_example": passed,
                            "rows": rows or [], "row_count": len(rows or [])}}


class AgentTests(unittest.TestCase):
    def test_all_switches_off_matches_v1_decisions(self):
        path = Path(__file__).resolve().parents[1] / "submission.py"
        spec = importlib.util.spec_from_file_location("v1_baseline", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        config = RepairConfig(schema=False, aggregation=False, duplicates=False, negation=False,
                              projection=False, remove_distinct=False, text_case=False)
        original = observation([])["issue_sql"]
        histories = [[], [check(original)],
                     [check(original), {"tool": "repair_hint", "observation": [original, "SELECT 1", "SELECT 1"]}],
                     [check(original), {"tool": "repair_hint", "observation": [original, "SELECT 1"]},
                      check("SELECT 1", True)]]
        for history in histories:
            obs = observation(history, 8 - len(history))
            self.assertEqual(StructuralRepairAgent(config).act(obs), module.create_agent().act(obs))

    def test_default_keeps_passing_baseline(self):
        original = observation([])["issue_sql"]
        history = [check(original, True), {"tool": "repair_hint", "observation": [original]}]
        self.assertEqual(StructuralRepairAgent().act(observation(history, 6)),
                         {"tool": "submit", "sql": original})

    def test_audit_switch_and_budget_reservation(self):
        original = observation([])["issue_sql"]
        history = [check(original, True), {"tool": "repair_hint", "observation": [original]}]
        agent = StructuralRepairAgent(replace(RepairConfig(), repair_on_public_match=True))
        self.assertEqual(agent.act(observation(history, 2)), {"tool": "schema"})
        self.assertEqual(agent.act(observation(history, 1)), {"tool": "submit", "sql": original})

    def test_candidate_is_checked_before_submit_and_feedback_is_reused(self):
        from test_duplicate_rules import SCHEMA
        original = observation([])["issue_sql"]
        history = [check(original, rows=[["Ann"], ["Ann"]]),
                   {"tool": "repair_hint", "observation": [original]},
                   {"tool": "schema", "observation": SCHEMA}]
        agent = StructuralRepairAgent(RepairConfig(schema=False, aggregation=False, negation=False))
        action = agent.act(observation(history, 5))
        self.assertEqual(action["tool"], "check")
        self.assertIn("DISTINCT", action["sql"])
        history.append(check(action["sql"], True, [["Ann"]]))
        self.assertEqual(agent.act(observation(history, 4)), {"tool": "submit", "sql": action["sql"]})
        history[-1]["observation"]["matches_example"] = False
        # The same AST cannot be checked again in a new textual format.
        self.assertEqual(agent.act(observation(history, 4)), {"tool": "submit", "sql": original})

    def test_invalid_switches_fail_early(self):
        with tempfile.TemporaryDirectory() as folder:
            for index, values in enumerate(({"schema": "false"}, {"scheam": False},
                                            {"max_repair_checks": 8}, {"max_repair_checks": True})):
                path = Path(folder) / f"invalid-{index}.json"
                path.write_text(json.dumps(values), encoding="utf-8")
                with self.assertRaises(ValueError):
                    load_config(path)

    def test_previous_full_checkpoint_reproduces_original_rule_set(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "old-config.json"
            path.write_text(json.dumps(dict.fromkeys(("schema", "aggregation", "duplicates", "negation"), True)))
            self.assertEqual(load_config(path), replace(RepairConfig(), projection=False,
                                                       remove_distinct=False, text_case=False))


if __name__ == "__main__":
    unittest.main()
