import sqlite3
import unittest
from dataclasses import replace
from pathlib import Path

from mp3_sql.environment import replay, rollout
from sql_repair_v2.agent import RepairConfig, StructuralRepairAgent, load_config
from sql_repair_v2.example_rules import generate
from test_repair_loop import FixtureTools


class ExampleRuleTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.executescript(
            "CREATE TABLE people(name TEXT, age INTEGER);"
            "INSERT INTO people VALUES ('Ann', 31), ('Ann', 32), ('Ben', 40);"
        )
        self.config = RepairConfig()

    def proposals(self, sql, columns, question="List the names", row_count=1):
        cursor = self.db.execute(sql)
        feedback = {"ok": True, "columns": [item[0] for item in cursor.description],
                    "row_count": len(cursor.fetchall()), "matches_example": False}
        return generate(sql, question, feedback, {"columns": columns, "row_count": row_count},
                        self.config)

    def test_projection_preserves_ranking_by_removed_alias(self):
        sql = "SELECT name, COUNT(*) AS n FROM people GROUP BY name ORDER BY n DESC LIMIT 1"
        candidate, = self.proposals(sql, ["name"])
        self.assertEqual(self.db.execute(candidate.sql).fetchall(), [("Ann",)])

    def test_reorder_aliased_aggregates_and_keep_values(self):
        sql = "SELECT MIN(p.age) AS youngest, MAX(p.age) AS oldest FROM people p"
        candidate, = self.proposals(sql, ["max(age)", "min(age)"])
        self.assertEqual(self.db.execute(candidate.sql).fetchall(), [(40, 31)])

    def test_skip_ambiguous_columns_ordinals_and_missing_aliases(self):
        cases = [("SELECT a.name, b.name FROM people a, people b", ["name"]),
                 ("SELECT name, age FROM people ORDER BY 2", ["name"]),
                 ("SELECT name, age FROM people GROUP BY 1", ["age"]),
                 ("SELECT name, COUNT(*) AS n FROM people GROUP BY name HAVING n > 1", ["name"]),
                 ("SELECT * FROM people", ["name"])]
        for sql, columns in cases:
            with self.subTest(sql=sql):
                self.assertEqual(self.proposals(sql, columns), [])

    def test_remove_outer_distinct_only_when_question_allows_duplicates(self):
        sql = "SELECT DISTINCT name FROM people"
        candidate, = self.proposals(sql, ["name"], row_count=3)
        self.assertEqual(self.db.execute(candidate.sql).fetchall(), [("Ann",), ("Ann",), ("Ben",)])
        self.assertEqual(self.proposals(sql, ["name"], "List unique names"), [])
        self.assertEqual(self.proposals("SELECT COUNT(DISTINCT name) FROM people", ["COUNT(DISTINCT name)"]), [])

    def test_nocase_only_for_mentioned_text_and_equality(self):
        for predicate in ("name = 'ann'", "'ann' = name"):
            sql = f"SELECT age FROM people WHERE {predicate}"
            candidate, = self.proposals(sql, ["age"], "List Ann's ages")
            self.assertEqual(self.db.execute(candidate.sql).fetchall(), [(31,), (32,)])
            self.assertEqual(self.proposals(sql, ["age"], "List Joanne's ages"), [])
        self.assertEqual(self.proposals("SELECT age FROM people WHERE name != 'ann'",
                                        ["age"], "List Ann's ages"), [])

    def test_check_before_schema_and_budget_replay(self):
        row = {"id": "fixture", "question": "Who has the most records?", "ordered": True,
               "issue_sql": "SELECT name, COUNT(*) AS n FROM people GROUP BY name ORDER BY n DESC LIMIT 1",
               "example": {"columns": ["name"], "rows": [["Ann"]], "row_count": 1}}
        tools = FixtureTools(self.db)
        prediction = rollout(row, tools, StructuralRepairAgent(), budget=3)
        self.assertEqual([e["tool"] for e in prediction["trace"]], ["check", "repair_hint", "check", "submit"])
        self.assertEqual(replay(row, tools, prediction, budget=3), prediction["sql"])
        off = replace(self.config, projection=False)
        self.assertEqual(rollout(row, tools, StructuralRepairAgent(off), budget=3)["sql"], row["issue_sql"])

    def test_default_checkpoint_enables_all_three(self):
        path = Path(__file__).resolve().parents[1] / "config-v2.json"
        self.assertEqual(load_config(path), RepairConfig())


if __name__ == "__main__":
    unittest.main()
