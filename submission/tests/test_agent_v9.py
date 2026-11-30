import sqlite3
import unittest

from mp3_sql.environment import replay, rollout
from mp3_sql.sqlite_tool import validate_sql
from sql_grounding_v9 import links, probe
from sql_repair_v2.common import parse_select
from sql_repair_v6 import Relations
from sql_semantics_v9 import foreign_key_edit
from submission_v9 import GroundedAgent, _value_edits
from test_agent_v3 import ExampleTools
from test_repair_loop import SCHEMA


class GroundedRepairTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.executescript("""
            CREATE TABLE teachers(id INTEGER, classroom INTEGER, firstname TEXT);
            CREATE TABLE pupils(id INTEGER, classroom INTEGER, grade INTEGER);
            INSERT INTO teachers VALUES(1, 10, 'O''Neil'), (2, 20, 'Ann');
            INSERT INTO pupils VALUES(2, 10, 1);
        """)
        self.tools = ExampleTools(self.db)

    def test_probe_treats_names_with_quotes_as_data(self):
        obs = {"task": {"question": "Find O'Neil's details for the name \"O'Neil\"."},
               "example": {"columns": ["firstname"]}}
        sql, slots = probe(obs, SCHEMA, [])
        validate_sql(sql)
        rows = self.db.execute(sql).fetchall()
        self.assertEqual(links({"ok": True, "rows": rows}, slots)["o'neil"],
                         [("teachers", "firstname", "O'Neil")])

    def test_spelling_evidence_respects_table_scope_and_ambiguity(self):
        tree = parse_select("SELECT p.id FROM teachers p WHERE p.firstname = 'ann'")
        wrong = {"ann": [("pupils", "firstname", "Ann")]}
        self.assertIsNone(_value_edits(tree, wrong))
        self.assertIsNone(_value_edits(tree, {"ann": [("teachers", "firstname", "ANN"),
                                                     ("teachers", "firstname", "Ann")]}))
        self.assertIn("'Ann'", _value_edits(tree, {"ann": [("teachers", "firstname", "Ann")]}))

    def test_key_edit_preserves_aliases_and_predicate(self):
        sql = "SELECT t.firstname FROM teachers t JOIN pupils p ON t.id = p.id WHERE p.grade = 1"
        fixed = foreign_key_edit(sql, Relations(SCHEMA), "List teachers with grade 1 pupils.")
        self.assertEqual(self.db.execute(fixed).fetchall(), [("O'Neil",)])
        self.assertIsNone(foreign_key_edit(fixed, Relations(SCHEMA), "List teachers."))

    def test_original_and_every_replacement_are_checked_within_budget(self):
        sql = "SELECT t.firstname FROM teachers t JOIN pupils p ON t.id = p.id WHERE p.grade = 1"
        row = {"id": "synthetic", "question": "List teacher first names for pupils in grade 1.",
               "issue_sql": sql, "ordered": False,
               "example": {"columns": ["firstname"], "rows": [["O'Neil"]], "row_count": 1}}
        for budget in range(9):
            with self.subTest(budget=budget):
                result = rollout(row, self.tools, GroundedAgent(), budget)
                self.assertEqual(replay(row, self.tools, result, budget), result["sql"])
                if budget:
                    self.assertEqual((result["trace"][0]["tool"], result["trace"][0]["sql"]), ("check", sql))
                if result["sql"] != sql:
                    self.assertTrue(any(e["tool"] == "check" and e["sql"] == result["sql"]
                                        and e["observation"]["matches_example"] for e in result["trace"]))
                if budget == 8:
                    self.assertEqual(self.db.execute(result["sql"]).fetchall(), [("O'Neil",)])
