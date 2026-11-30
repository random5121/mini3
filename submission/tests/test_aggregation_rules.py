import sqlite3
import unittest
from contextlib import closing

from sqlglot import exp, parse_one

from sql_repair_v2.aggregation_rules import generate


SCHEMA = [{
    "name": "degrees",
    "columns": [
        {"name": "id", "type": "INTEGER", "pk": 1},
        {"name": "Year", "type": "INTEGER", "pk": 0},
        {"name": "Degrees", "type": "INTEGER", "pk": 0},
        {"name": "Department", "type": "TEXT", "pk": 0},
    ],
    "foreign_keys": [],
}]


class AggregationRuleTests(unittest.TestCase):
    def candidates(self, sql, question):
        return generate(sql, question, SCHEMA, {}, {})

    def test_rank_year_by_total_not_largest_row(self):
        candidates = self.candidates(
            "SELECT Year FROM degrees ORDER BY Degrees DESC LIMIT 1",
            "In which year were the most degrees awarded?",
        )
        self.assertEqual(len(candidates), 1)
        tree = parse_one(candidates[0].sql, read="sqlite")
        self.assertIsNotNone(tree.args.get("group"))
        self.assertIsInstance(tree.args["order"].expressions[0].this, exp.Sum)
        with closing(sqlite3.connect(":memory:")) as db:
            db.executescript("""
                CREATE TABLE degrees (id INTEGER PRIMARY KEY, Year INTEGER, Degrees INTEGER, Department TEXT);
                INSERT INTO degrees VALUES (1,2020,6,'A'),(2,2020,6,'B'),(3,2021,10,'A');
            """)
            self.assertEqual(db.execute(candidates[0].sql).fetchall(), [(2020,)])

    def test_rank_average_keeps_direction_and_limit(self):
        candidates = self.candidates(
            "SELECT Year FROM degrees ORDER BY Degrees ASC LIMIT 1",
            "Which year has the lowest average degrees?",
        )
        tree = parse_one(candidates[0].sql, read="sqlite")
        self.assertIsInstance(tree.args["order"].expressions[0].this, exp.Avg)
        self.assertFalse(tree.args["order"].expressions[0].args.get("desc"))
        self.assertEqual(tree.args["limit"].expression.this, "1")

    def test_single_record_superlative_is_not_grouped(self):
        self.assertEqual(self.candidates(
            "SELECT Year FROM degrees ORDER BY Degrees DESC LIMIT 1",
            "Show the record with the highest degrees.",
        ), [])

    def test_existing_group_and_text_measure_are_not_rewritten(self):
        self.assertEqual(self.candidates(
            "SELECT Year FROM degrees GROUP BY Year ORDER BY SUM(Degrees) DESC LIMIT 1",
            "Which year awarded the most degrees?",
        ), [])
        self.assertEqual(self.candidates(
            "SELECT Year FROM degrees ORDER BY Department DESC LIMIT 1",
            "Which year had the most department?",
        ), [])

    def test_restore_per_group_aggregate(self):
        candidates = self.candidates(
            "SELECT Department, COUNT(*) FROM degrees",
            "How many records are there in each department?",
        )
        self.assertEqual(len(candidates), 1)
        self.assertIn("GROUP BY Department", candidates[0].sql)

    def test_explicit_average_replaces_sum_consistently(self):
        candidates = self.candidates(
            "SELECT SUM(Degrees) FROM degrees ORDER BY SUM(Degrees)",
            "What is the average degrees?",
        )
        self.assertEqual(len(candidates), 1)
        tree = parse_one(candidates[0].sql, read="sqlite")
        self.assertEqual(len(list(tree.find_all(exp.Sum))), 0)
        self.assertEqual(len(list(tree.find_all(exp.Avg))), 2)

    def test_total_number_does_not_sum_arbitrary_attribute(self):
        self.assertEqual(self.candidates(
            "SELECT COUNT(Year) FROM degrees",
            "What is the total number of year records?",
        ), [])

    def test_count_star_average_requires_argument_not_guessed(self):
        self.assertEqual(self.candidates(
            "SELECT COUNT(*) FROM degrees",
            "What is the average degrees?",
        ), [])

    def test_explicit_record_count_replaces_sum_of_key(self):
        candidates = self.candidates(
            "SELECT SUM(id) FROM degrees",
            "How many records are there?",
        )
        self.assertEqual(len(candidates), 1)
        self.assertEqual(candidates[0].sql, "SELECT COUNT(*) FROM degrees")

    def test_attribute_count_intent_does_not_count_records(self):
        self.assertEqual(self.candidates(
            "SELECT SUM(Degrees) FROM degrees",
            "How many degrees records are there?",
        ), [])

    def test_having_repair_preserves_row_filter(self):
        candidates = self.candidates(
            "SELECT Department, COUNT(*) FROM degrees WHERE Year > 2019 AND COUNT(*) > 1 GROUP BY Department",
            "Which departments have more than one record after 2019?",
        )
        self.assertEqual(len(candidates), 1)
        tree = parse_one(candidates[0].sql, read="sqlite")
        self.assertEqual(tree.args["where"].this.sql(), "Year > 2019")
        self.assertEqual(tree.args["having"].this.sql(), "COUNT(*) > 1")
        with closing(sqlite3.connect(":memory:")) as db:
            db.executescript("""
                CREATE TABLE degrees (id INTEGER PRIMARY KEY, Year INTEGER, Degrees INTEGER, Department TEXT);
                INSERT INTO degrees VALUES (1,2020,2,'A'),(2,2021,3,'A'),(3,2018,4,'B'),(4,2021,4,'B');
            """)
            self.assertEqual(db.execute(candidates[0].sql).fetchall(), [('A', 2)])

    def test_having_or_cannot_be_split(self):
        self.assertEqual(self.candidates(
            "SELECT Department, COUNT(*) FROM degrees WHERE Year > 2019 OR COUNT(*) > 1 GROUP BY Department",
            "Which departments have more than one record?",
        ), [])

    def test_primary_key_and_join_measure_not_summed(self):
        self.assertEqual(self.candidates(
            "SELECT Year FROM degrees ORDER BY id DESC LIMIT 1",
            "Which year has the largest total id?",
        ), [])
        self.assertEqual(self.candidates(
            "SELECT a.Year FROM degrees AS a JOIN degrees AS b ON a.Year=b.Year ORDER BY a.Degrees DESC LIMIT 1",
            "Which year has the most degrees?",
        ), [])


if __name__ == "__main__":
    unittest.main()
