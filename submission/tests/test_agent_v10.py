import sqlite3
import unittest

from sql_comparison_v10 import comparison_candidates, comparison_cue
from sql_filters_v10 import filter_candidates
from sql_repair_v7 import _read_tree
from submission_v10 import justifies_change


class SchemaRebuildTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.executescript("""
            CREATE TABLE runners(fname TEXT, lname TEXT, age INTEGER, team TEXT);
            INSERT INTO runners VALUES ('Anna','Lake',20,'A'),('Anna','Hill',40,'A'),
                                       ('Pat','Lake',45,'B');
        """)
        self.schema = [{"name": "runners", "columns": [
            {"name": c, "type": typ, "pk": 0} for c, typ in
            (("fname", "TEXT"), ("lname", "TEXT"), ("age", "INTEGER"), ("team", "TEXT"))
        ]}]

    def test_comparison_applies_before_grouping(self):
        q = "How many runners are older than average for each team?"
        obs = {"task": {"question": q}, "ordered": False, "example": {"columns": ["team", "count(*)"]}}
        sql = comparison_candidates(obs, self.schema, [], comparison_cue(q))[0]
        self.assertEqual(self.db.execute(sql).fetchall(), [("A", 1), ("B", 1)])

    def test_full_name_on_separate_columns(self):
        q = "What is the age of runner Anna Lake?"
        obs = {"task": {"question": q}, "ordered": False, "example": {"columns": ["age"]}}
        bad = _read_tree("SELECT age FROM runners WHERE lname = 'Anna Lake'")
        sql = filter_candidates(obs, self.schema, [bad])[0]
        self.assertEqual(self.db.execute(sql).fetchall(), [(20,)])

    def test_witnessed_condition_must_survive(self):
        obs = {"task": {"question": "Which runners on team A have age above 30?"},
               "example": {"columns": ["fname"]}}
        current = "SELECT fname FROM runners WHERE age > 30 AND team = 'A'"
        candidate = "SELECT fname FROM runners WHERE team = 'A'"
        self.assertFalse(justifies_change(current, candidate, obs, "filter"))
