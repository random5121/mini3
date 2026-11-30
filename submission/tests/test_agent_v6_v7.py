"""Exercise FK ambiguity, exhausted budgets and synthesis against synthetic SQLite."""

import sqlite3
import unittest

from mp3_sql.environment import replay, rollout
from submission_v6 import FailureRepairAgent
from submission_v7 import SchemaRepairAgent
from sql_repair_v6 import Relations
from test_agent_v3 import ExampleTools


def table(name, pk, columns, foreign_keys=()):
    return {"name": name, "columns": [
        {"name": col, "type": kind, "pk": int(col == pk)} for col, kind in columns],
        "foreign_keys": [{"from": src, "table": target, "to": dst}
                         for src, target, dst in foreign_keys]}


class AgentTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.executescript("""
            CREATE TABLE visits(visit_id INTEGER PRIMARY KEY, clinic_id INTEGER, label TEXT);
            CREATE TABLE clinics(clinic_id INTEGER PRIMARY KEY, district_id INTEGER);
            CREATE TABLE districts(district_id INTEGER PRIMARY KEY, district_name TEXT);
            INSERT INTO visits VALUES(1, 12, 'A'), (2, 12, 'A'), (3, 13, 'B');
            INSERT INTO clinics VALUES(12, 101), (13, 102);
            INSERT INTO districts VALUES(101, 'North'), (102, 'East');
        """)
        self.schema = [
            table("visits", "visit_id", [("visit_id","INTEGER"), ("clinic_id","INTEGER"), ("label","TEXT")],
                  [("clinic_id","clinics","clinic_id")]),
            table("clinics", "clinic_id", [("clinic_id","INTEGER"), ("district_id","INTEGER")],
                  [("district_id","districts","district_id")]),
            table("districts", "district_id", [("district_id","INTEGER"), ("district_name","TEXT")])]
        self.tools = ExampleTools(self.db)
        self.tools.schema = lambda row: self.schema

    def run_episode(self, agent, question, sql, labels, rows, budget=8):
        row = {"id": "fixture", "question": question, "issue_sql": sql, "ordered": True,
               "example": {"columns": labels, "rows": rows, "row_count": len(rows)}}
        pred = rollout(row, self.tools, agent, budget)
        self.assertEqual(replay(row, self.tools, pred, budget), pred["sql"])
        return pred

    def test_failed_direct_link_replaced_with_bridge(self):
        result = self.run_episode(FailureRepairAgent(), "List visits and their district names.",
                                  "SELECT v.visit_id, d.district_name FROM visits v JOIN districts d "
                                  "ON v.clinic_id=d.district_id ORDER BY v.visit_id",
                                  ["visit_id","district_name"], [[1,"North"],[2,"North"],[3,"East"]])
        self.assertIn("clinics", result["sql"])
        self.assertTrue(result["trace"][-2]["observation"]["matches_example"])

    def test_equal_paths_are_ambiguous_and_missing_fk_can_be_inferred(self):
        self.schema[1]["foreign_keys"] = []
        self.schema[1]["columns"][1]["type"] = "decimal(4,0)"
        self.schema[2]["columns"][0]["type"] = "numeric(4,0)"
        graph = Relations(self.schema)
        self.assertEqual(len(graph.path("visits", "districts")), 2)
        self.schema[1]["foreign_keys"] = [{"from":"district_id","to":"district_id","table":"districts"}]
        self.schema[0]["columns"].append({"name":"backup_id","type":"INTEGER","pk":0})
        self.schema[0]["foreign_keys"].append({"from":"backup_id","to":"clinic_id","table":"clinics"})
        self.assertIsNone(Relations(self.schema).path("visits","districts"))

    def test_v6_skips_passing_query_and_honours_last_call(self):
        result = self.run_episode(FailureRepairAgent(), "List labels.", "SELECT label FROM visits",
                                  ["label"], [["A"], ["A"], ["B"]])
        self.assertEqual(result["tool_calls"], 2)
        result = self.run_episode(FailureRepairAgent(), "List labels.", "SELECT 0", ["label"], [["A"]], 1)
        self.assertEqual(result["sql"], "SELECT 0")

    def test_regenerate_most_frequent_label(self):
        result = self.run_episode(SchemaRepairAgent(), "Which label is the most common among visits?",
                                  "SELECT label FROM visits ORDER BY label DESC LIMIT 1", ["label"], [["A"]])
        self.assertIn("COUNT(*)", result["sql"].upper())
        self.assertTrue(result["trace"][-2]["observation"]["matches_example"])

    def test_audit_cannot_submit_failed_removal_of_distinct(self):
        draft = "SELECT DISTINCT label FROM visits"
        result = self.run_episode(SchemaRepairAgent(audit=True), "List labels.", draft, ["label"], [["A"], ["B"]])
        self.assertFalse(result["trace"][-2]["observation"]["matches_example"])
        self.assertEqual(result["sql"], draft)
