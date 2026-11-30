"""Exercise joint edits and ambiguous empty results through real tool traces."""

import sqlite3
import unittest

from mp3_sql.environment import replay, rollout
from submission_v4 import RepairAgentV4
from test_agent_v3 import ExampleTools
from sql_repair_v4 import joint_repairs


class V4Tests(unittest.TestCase):
    def setUp(self):
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.executescript("""
            CREATE TABLE teachers(id INTEGER, classroom INTEGER, firstname TEXT);
            CREATE TABLE pupils(id INTEGER, classroom INTEGER, grade INTEGER);
            INSERT INTO teachers VALUES (1, 10, 'Ann'), (2, 20, 'Ben');
            INSERT INTO pupils VALUES (3, 10, 1);
        """)
        self.tools = ExampleTools(db)

    def run_query(self, sql, question, rows, agent):
        task = {"id": "fixture", "ordered": True, "question": question, "issue_sql": sql,
                "example": {"columns": ["firstname"], "rows": rows, "row_count": len(rows)}}
        prediction = rollout(task, self.tools, agent)
        self.assertEqual(replay(task, self.tools, prediction), prediction["sql"])
        return prediction

    def test_joint_edit_recovers_missing_teacher(self):
        sql = ("SELECT p.grade FROM teachers t JOIN pupils p ON p.classroom = t.classroom "
               "WHERE t.id > 0 ORDER BY t.id")
        question = "List the first names of teachers with a positive id, ordered by id."
        result = self.run_query(sql, question, [["Ann"], ["Ben"]], RepairAgentV4())
        self.assertNotIn("JOIN", result["sql"])
        self.assertIn("WHERE", result["sql"])
        self.assertTrue(result["trace"][-2]["observation"]["matches_example"])
        observation = {"task": {"question": "List teacher names for teachers with pupils."},
                       "history": result["trace"][:1], "issue_sql": sql,
                       "example": {"columns": ["firstname"]}}
        self.assertEqual(joint_repairs(observation, self.tools.schema({})), [])

    def test_empty_result_requires_evidence_to_remove_filter(self):
        sql = "SELECT firstname FROM teachers WHERE classroom = 99"
        hint = sql + " AND id > 20"
        self.tools.repair_hint = lambda row: [hint]
        for question, expected in [
                ("List teachers' first names in classroom 99.", sql),
                ("List teachers' first names in classroom 99 with id above 20.", hint)]:
            with self.subTest(question=question):
                result = self.run_query(sql, question, [], RepairAgentV4())
                self.assertEqual(result["sql"], expected)
                self.assertEqual(result["tool_calls"], 3)
        result = self.run_query(sql, "List teachers in classroom 99.", [],
                                RepairAgentV4(rerank=False))
        self.assertEqual(result["sql"], hint)
