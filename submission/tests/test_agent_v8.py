import sqlite3
import unittest

from mp3_sql.environment import replay, rollout
from submission_v7 import SchemaRepairAgent
from submission_v8 import RankedAgent
from sql_intent_v8 import IntentAgent
from sql_values_v8 import ValueGroundingAgent, _repair
from test_agent_v3 import ExampleTools
from sql_repair_v2.common import parse_select
from sql_shapes_v8 import ShapeAgent, inputs


class V8Tests(unittest.TestCase):
    def setUp(self):
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.executescript("""
            CREATE TABLE teachers(firstname TEXT, classroom INTEGER, grade INTEGER);
            INSERT INTO teachers VALUES ('Ann', 4, 3), ('Ann', 5, 4), ('Ben', 6, 5);
        """)
        self.tools = ExampleTools(db)

    def run_episode(self, agent, sql, question, values, budget=8):
        row = {"id": "fixture", "issue_sql": sql, "question": question, "ordered": False,
               "example": {"columns":["firstname"], "row_count":len(values), "rows":values}}
        p = rollout(row, self.tools, agent, budget)
        self.assertEqual(replay(row, self.tools, p, budget), p["sql"])
        return p

    def test_high_model_score_cannot_override_failed_check(self):
        sql = "SELECT DISTINCT firstname FROM teachers"
        agent = RankedAgent({"weights":{"outer_distinct":-10}, "margin":0})
        p = self.run_episode(agent, sql, "List the teachers' first names.", [["Ann"],["Ben"]])
        self.assertEqual(p["sql"], sql)
        self.assertFalse(p["trace"][-2]["observation"]["matches_example"])

    def test_universal_compares_to_maximum_on_empty_public_result(self):
        sql = "SELECT firstname FROM teachers WHERE grade > (SELECT grade FROM teachers WHERE classroom = 99)"
        agent = IntentAgent(SchemaRepairAgent())
        p = self.run_episode(agent, sql, "Who has a higher grade than every teacher in classroom 99?", [])
        self.assertIn("MAX(grade)", p["sql"])
        self.assertTrue(p["trace"][-2]["observation"]["matches_example"])

    def test_value_probe_must_be_checked_before_switching(self):
        sql = "SELECT firstname FROM teachers WHERE firstname = 'ANN' AND classroom = 99"
        p = self.run_episode(ValueGroundingAgent(SchemaRepairAgent()), sql,
                             "List Ann in classroom 99.", [])
        self.assertEqual([e["tool"] for e in p["trace"]][-3:], ["execute","check","submit"])
        self.assertIn("'Ann'", p["sql"])
        p = self.run_episode(ValueGroundingAgent(SchemaRepairAgent()), sql,
                             "List Ann in classroom 99.", [], budget=3)
        self.assertEqual(p["sql"], sql)

    def test_competing_spellings_are_ambiguous(self):
        tree = parse_select("SELECT firstname FROM teachers WHERE firstname='New York'")
        probe = (tree, 0, "New York", "fixture")
        self.assertIsNone(_repair(probe, {"ok":True, "rows":[["New York City"],["New York State"]]}))

    def test_shape_selector_can_use_a_checked_alternative_at_zero_budget(self):
        sql = "SELECT firstname FROM teachers WHERE classroom = 99"
        hint = "SELECT DISTINCT firstname FROM teachers WHERE classroom = 99"
        self.tools.repair_hint = lambda _: [hint]
        agent = ShapeAgent({"outer_distinct": [-3, {}]}, search=False)
        p = self.run_episode(agent, sql, "List the first names of teachers in classroom 99.", [], budget=3)
        self.assertEqual(p["sql"], sql)
        self.assertEqual(p["tool_calls"], 3)

    def test_shape_features_do_not_encode_task_numbers_or_database_names(self):
        first = inputs("List 30 records", ["count(*)"], False, "SELECT COUNT(*) FROM red")
        second = inputs("List 50 records", ["count(*)"], False, "SELECT COUNT(*) FROM blue")
        self.assertEqual(first, second)
