"""Check decisions when several SQL statements can match a public empty result."""

import sqlite3
import unittest

from mp3_sql.environment import replay, rollout
from submission_v5 import RepairAgentV5
from sql_repair_v5 import evidence
from test_agent_v3 import ExampleTools


class V5Tests(unittest.TestCase):
    def setUp(self):
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.execute("CREATE TABLE teachers(firstname TEXT, classroom INTEGER, age INTEGER)")
        db.execute("INSERT INTO teachers VALUES ('Ada', 4, 20)")
        self.tools = ExampleTools(db)

    def episode(self, question, sql, hints=(), headers=("firstname",), rows=(), **kwargs):
        task = {"id": "fixture", "ordered": False, "question": question, "issue_sql": sql,
                "example": {"columns": list(headers), "rows": list(rows), "row_count": len(rows)}}
        self.tools.repair_hint = lambda _: list(hints)
        pred = rollout(task, self.tools, RepairAgentV5(**kwargs))
        self.assertEqual(replay(task, self.tools, pred), pred["sql"])
        return pred

    def test_rank_passed_alternative_with_different_projection(self):
        sql = "SELECT firstname FROM teachers WHERE classroom = 99"
        hint = "SELECT classroom AS firstname FROM teachers WHERE classroom = 99"
        p = self.episode("List the first names of teachers in classroom 99.", sql, [hint],
                         challenge=False)
        self.assertEqual(p["sql"], sql)
        self.assertEqual(p["tool_calls"], 3)

    def test_challenge_singleton_and_require_its_check(self):
        sql = "SELECT firstname FROM teachers WHERE classroom = 99 AND age > 20"
        question = "Give teachers' first names in classroom 99."
        p = self.episode(question, sql)
        self.assertNotIn("age", p["sql"].lower())
        self.assertTrue(p["trace"][-2]["observation"]["matches_example"])
        p = self.episode(question, sql, challenge=False)
        self.assertEqual(p["sql"], sql)

    def test_failed_challenge_cannot_replace_v4(self):
        sql = "SELECT firstname FROM teachers WHERE classroom = 4 AND age > 20"
        p = self.episode("List the first names of teachers in classroom 4.", sql)
        self.assertFalse(p["trace"][-2]["observation"]["matches_example"])
        self.assertEqual(p["sql"], sql)

    def test_correct_threshold_then_reorder_on_empty_example(self):
        sql = "SELECT age, firstname FROM teachers WHERE age > 30"
        p = self.episode("List first name and age for teachers aged at least 30.", sql,
                         headers=("firstname", "age"))
        self.assertIn("age >= 30", p["sql"])
        self.assertTrue(p["sql"].startswith("SELECT firstname, age"))
        self.assertEqual(p["tool_calls"], 4)

    def test_nonempty_public_sample_stays_on_v4_path(self):
        sql = "SELECT firstname FROM teachers WHERE classroom = 4"
        p = self.episode("List first names in classroom 4.", sql, rows=(["Ada"],))
        self.assertEqual(p["sql"], sql)
        self.assertEqual(p["tool_calls"], 2)

    def test_excluded_threshold_is_not_reversed(self):
        sql = "SELECT firstname FROM teachers WHERE classroom = 99 AND age <= 30"
        p = self.episode("List teachers in classroom 99, excluding those aged over 30.", sql)
        self.assertEqual(p["sql"], sql)
        self.assertEqual(p["tool_calls"], 2)

    def test_substring_of_place_name_is_not_additional_filter_evidence(self):
        q = "List places named Silver Lake."
        base = "SELECT name FROM places WHERE name = 'Silver Lake'"
        self.assertEqual(evidence(base, q, ["name"]),
                         evidence(base + " AND category = 'Lake'", q, ["name"]))
