from contextlib import closing
import sqlite3
import unittest

from sql_repair_v2.duplicate_rules import generate


SCHEMA = [
    {"name": "students", "columns": [
        {"name": "id", "type": "INTEGER", "pk": 1},
        {"name": "name", "type": "TEXT", "pk": 0}], "foreign_keys": []},
    {"name": "enrolments", "columns": [
        {"name": "id", "type": "INTEGER", "pk": 1},
        {"name": "student_id", "type": "INTEGER", "pk": 0}], "foreign_keys": []},
]
JOIN = " FROM students AS s JOIN enrolments AS e ON s.id = e.student_id"


class DuplicateRulesTests(unittest.TestCase):
    def test_distinct_requires_observed_duplicate_or_explicit_intent(self):
        sql = "SELECT s.name" + JOIN
        self.assertEqual(generate(sql, "List students", SCHEMA, {}, {}), [])
        result = generate(sql, "List students", SCHEMA,
                          {"ok": True, "rows": [["Ann"], ["Ann"]], "row_count": 2},
                          {"row_count": 1})
        self.assertEqual(len(result), 1)
        with closing(sqlite3.connect(":memory:")) as db:
            db.executescript("CREATE TABLE students(id INTEGER PRIMARY KEY, name TEXT);"
                             "CREATE TABLE enrolments(id INTEGER PRIMARY KEY, student_id INTEGER);"
                             "INSERT INTO students VALUES(1, 'Ann');"
                             "INSERT INTO enrolments VALUES(1,1),(2,1);")
            self.assertEqual(db.execute(result[0].sql).fetchall(), [("Ann",)])

    def test_count_entities_not_joined_records(self):
        result = generate("SELECT COUNT(*)" + JOIN, "How many students are enrolled?", SCHEMA, {}, {})
        self.assertEqual(len(result), 1)
        with closing(sqlite3.connect(":memory:")) as db:
            db.executescript("CREATE TABLE students(id INTEGER PRIMARY KEY, name TEXT);"
                             "CREATE TABLE enrolments(id INTEGER PRIMARY KEY, student_id INTEGER);"
                             "INSERT INTO students VALUES(1, 'Ann'),(2, 'Ben');"
                             "INSERT INTO enrolments VALUES(1,1),(2,1),(3,2);")
            self.assertEqual(db.execute(result[0].sql).fetchall(), [(2,)])

    def test_count_other_entity_is_not_rewritten(self):
        self.assertEqual(generate("SELECT COUNT(*)" + JOIN,
                                  "How many enrolments are recorded?", SCHEMA, {}, {}), [])

    def test_one_to_one_join_does_not_trigger_entity_count(self):
        sql = "SELECT COUNT(*) FROM students s JOIN enrolments e ON s.id=e.id"
        self.assertEqual(generate(sql, "How many students?", SCHEMA, {}, {}), [])

    def test_distinct_does_not_rewrite_group_limit_or_existing_distinct(self):
        for sql in ("SELECT DISTINCT s.name" + JOIN,
                    "SELECT s.name" + JOIN + " LIMIT 1",
                    "SELECT s.name" + JOIN + " GROUP BY s.name"):
            self.assertEqual(generate(sql, "List different students", SCHEMA, {}, {}), [])


if __name__ == "__main__":
    unittest.main()
