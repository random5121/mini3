"""Check v3 decisions through the official episode protocol on synthetic data."""

import sqlite3
import tempfile
import unittest
from pathlib import Path

from mp3_sql.environment import replay, rollout
from submission_v3 import create_agent
from test_repair_loop import FixtureTools


class ExampleTools(FixtureTools):
    def query(self, row, sql, check):
        feedback = super().query(row, sql, check=False)
        if check:
            feedback["matches_example"] = (
                feedback["ok"] and feedback["rows"] == row["example"]["rows"]
                and feedback["row_count"] == row["example"]["row_count"]
                and len(feedback["columns"]) == len(row["example"]["columns"])
            )
        return feedback


class V3Tests(unittest.TestCase):
    join = " FROM teachers t JOIN pupils p ON t.classroom = p.classroom"

    def setUp(self):
        connection = sqlite3.connect(":memory:")
        self.addCleanup(connection.close)
        connection.executescript(
            "CREATE TABLE teachers(id INTEGER PRIMARY KEY, classroom INTEGER, firstname TEXT);"
            "CREATE TABLE pupils(id INTEGER PRIMARY KEY, classroom INTEGER, grade INTEGER);"
            "INSERT INTO teachers VALUES (1, 10, 'Ann'), (2, 20, 'Ben');"
            "INSERT INTO pupils VALUES (1, 10, 1), (2, 10, 1);"
        )
        self.tools = ExampleTools(connection)

    def run_episode(self, sql, columns, rows, question, budget=8, checkpoint=None):
        row = {"id": "fixture", "question": question, "issue_sql": sql, "ordered": True,
               "example": {"columns": columns, "rows": rows, "row_count": len(rows),
                           "truncated": False}}
        prediction = rollout(row, self.tools, create_agent(checkpoint), budget=budget)
        self.assertEqual(replay(row, self.tools, prediction, budget), prediction["sql"])
        return prediction

    def test_removing_join_recovers_teacher_with_no_pupils(self):
        draft = "SELECT t.firstname" + self.join + " ORDER BY t.firstname"
        result = self.run_episode(draft, ["firstname"], [["Ann"], ["Ben"]], "List all teachers' first names.")
        check = result["trace"][-2]
        self.assertTrue(check["observation"]["matches_example"])
        self.assertEqual(check["sql"], result["sql"])
        self.assertNotIn("JOIN", check["sql"].upper())

    def test_join_checked_before_rebuilding_missing_output_columns(self):
        draft = "SELECT t.classroom" + self.join + " GROUP BY t.classroom ORDER BY t.classroom"
        result = self.run_episode(draft, ["firstname", "count(*)"], [["Ann", 2]],
                                  "List teacher names and their pupil counts.")
        checks = [e for e in result["trace"] if e["tool"] == "check"]
        self.assertEqual(checks[0]["sql"], draft)
        self.assertNotIn("JOIN", checks[1]["sql"].upper())
        self.assertFalse(checks[1]["observation"]["matches_example"])
        self.assertEqual(checks[-1]["sql"], result["sql"])
        self.assertTrue(checks[-1]["observation"]["matches_example"])
        self.assertIn("JOIN", result["sql"].upper())
        self.assertIn("COUNT(*)", result["sql"].upper())

    def test_short_budget_keeps_checked_draft(self):
        draft = "SELECT t.classroom" + self.join + " GROUP BY t.classroom ORDER BY t.classroom"
        result = self.run_episode(draft, ["firstname", "count(*)"], [["Ann", 2]],
                                  "List teacher names and their pupil counts.", budget=4)
        self.assertEqual(result["tool_calls"], 4)
        self.assertEqual(result["sql"], draft)

    def test_passing_join_is_submitted_without_fallback(self):
        draft = "SELECT t.firstname" + self.join + " ORDER BY t.firstname"
        result = self.run_episode(draft, ["firstname"], [["Ann"], ["Ann"]], "List the teacher of each pupil.")
        self.assertEqual(result["sql"], draft)
        self.assertEqual([e["tool"] for e in result["trace"]], ["check", "repair_hint", "submit"])

    def test_v2_and_v3_share_repair_check_cap(self):
        draft = ("SELECT t.classroom, p.id" + self.join +
                 " WHERE t.firstname = 'ann' GROUP BY t.classroom")
        with tempfile.TemporaryDirectory() as folder:
            config = Path(folder) / "one-check.json"
            config.write_text('{"max_repair_checks": 1}', encoding="utf8")
            result = self.run_episode(draft, ["firstname", "count(*)"], [["Ann", 2]],
                                      "List Ann's name and pupil count.", checkpoint=config)
        checks = [e for e in result["trace"] if e["tool"] == "check"]
        self.assertEqual(len(checks), 2)
        self.assertIn("NOCASE", checks[-1]["sql"].upper())
        self.assertEqual(result["sql"], draft)

    def test_skip_ambiguous_and_repeated_headers(self):
        cases = [("SELECT t.firstname" + self.join + " ORDER BY p.id", ["id"], [[1], [2]]),
                 ("SELECT classroom FROM teachers ORDER BY id", ["firstname", "firstname"],
                  [["Ann", "Ann"], ["Ben", "Ben"]])]
        for draft, columns, rows in cases:
            with self.subTest(columns=columns):
                result = self.run_episode(draft, columns, rows, "List the requested fields.")
                self.assertEqual(result["sql"], draft)
                self.assertEqual(sum(e["tool"] == "check" for e in result["trace"]), 1)


if __name__ == "__main__":
    unittest.main()
