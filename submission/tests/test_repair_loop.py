"""Exercise chained repairs against the real episode/replay protocol on fixtures."""

import sqlite3
import unittest

from mp3_sql.environment import replay, rollout
from sql_repair_v2.agent import RepairConfig, StructuralRepairAgent


SCHEMA = [
    {"name": "teachers", "columns": [
        {"name": "id", "type": "INTEGER", "pk": 1},
        {"name": "classroom", "type": "INTEGER", "pk": 0},
        {"name": "firstname", "type": "TEXT", "pk": 0}], "foreign_keys": []},
    {"name": "pupils", "columns": [
        {"name": "id", "type": "INTEGER", "pk": 1},
        {"name": "classroom", "type": "INTEGER", "pk": 0},
        {"name": "grade", "type": "INTEGER", "pk": 0}], "foreign_keys": [
            {"table": "teachers", "from": "classroom", "to": "classroom"}]},
]


class FixtureTools:
    def __init__(self, connection):
        self.connection = connection

    def schema(self, row):
        return SCHEMA

    def repair_hint(self, row):
        return [row["issue_sql"]] * 4

    def query(self, row, sql, check):
        try:
            cursor = self.connection.execute(sql)
            rows = [list(item) for item in cursor.fetchall()]
            result = {"ok": True, "columns": [item[0] for item in cursor.description],
                      "rows": rows[:8], "row_count": len(rows), "truncated": len(rows) > 8,
                      "error": None}
        except sqlite3.Error as error:
            result = {"ok": False, "columns": [], "rows": [], "row_count": 0,
                      "truncated": False,
                      "error": {"type": type(error).__name__, "message": str(error)}}
        if check:
            result["matches_example"] = result["ok"] and rows == [["Ann"]]
        return result


class RepairLoopTests(unittest.TestCase):
    def setUp(self):
        self.connection = sqlite3.connect(":memory:")
        self.addCleanup(self.connection.close)
        self.connection.executescript(
            "CREATE TABLE teachers(id INTEGER PRIMARY KEY,classroom INTEGER,firstname TEXT);"
            "CREATE TABLE pupils(id INTEGER PRIMARY KEY,classroom INTEGER,grade INTEGER);"
            "INSERT INTO teachers VALUES(1,10,'Ann'),(2,20,'Ben');"
            "INSERT INTO pupils VALUES(1,10,1),(2,10,1),(3,20,2);"
        )
        self.row = {"id": "synthetic-chain", "question": "List different teacher firstnames for grade 1",
                    "issue_sql": "SELECT firstname FROM teachers WHERE grade=1",
                    "ordered": False, "example": {"columns": ["firstname"], "rows": [["Ann"]],
                                                   "row_count": 1, "truncated": False}}
        self.tools = FixtureTools(self.connection)

    def test_join_then_distinct_and_independent_replay(self):
        prediction = rollout(self.row, self.tools, StructuralRepairAgent())
        self.assertIn("JOIN", prediction["sql"])
        self.assertIn("DISTINCT", prediction["sql"])
        self.assertEqual(prediction["tool_calls"], 5)
        self.assertEqual(replay(self.row, self.tools, prediction), prediction["sql"])

    def test_repair_check_cap_prevents_unchecked_final_submission(self):
        prediction = rollout(self.row, self.tools,
                             StructuralRepairAgent(RepairConfig(max_repair_checks=1)))
        self.assertEqual(prediction["sql"], self.row["issue_sql"])
        self.assertEqual(prediction["tool_calls"], 4)
        self.assertEqual(replay(self.row, self.tools, prediction), prediction["sql"])


if __name__ == "__main__":
    unittest.main()
