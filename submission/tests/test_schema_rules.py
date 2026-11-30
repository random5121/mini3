"""Synthetic schemas and in-memory SQLite data, never benchmark databases."""

import sqlite3
import unittest
from contextlib import closing

from sqlglot import exp, parse_one

from sql_repair_v2.schema_rules import generate


def table(name, columns, foreign_keys=()):
    return {"name": name,
            "columns": [{"name": column, "type": kind, "pk": 0, "not_null": False}
                        for column, kind in columns],
            "foreign_keys": list(foreign_keys)}


def error(message):
    return {"ok": False, "error": {"type": "OperationalError", "message": message}}


class SchemaRuleTests(unittest.TestCase):
    def setUp(self):
        self.students = table("students", [("student_id", "INTEGER"),
                                           ("full_name", "TEXT"), ("school_id", "INTEGER")],
                              [{"table": "schools", "from": "school_id", "to": "school_id"}])
        self.schools = table("schools", [("school_id", "INTEGER"), ("city", "TEXT")])
        self.schema = [self.students, self.schools]

    def test_requires_real_column_error(self):
        self.assertEqual(generate("SELECT full_nam FROM students", "", self.schema,
                                  {"ok": True, "error": None}, {}), [])

    def test_replaces_physical_table_qualifier_after_alias(self):
        result = generate("SELECT students.full_name FROM students AS s", "", self.schema,
                          error("no such column: students.full_name"), {})
        self.assertEqual(len(result), 1)
        column = next(parse_one(result[0].sql).find_all(exp.Column))
        self.assertEqual(column.table, "s")
        self.assertEqual(column.name, "full_name")

    def test_repairs_unique_owner_already_in_scope(self):
        sql = "SELECT s.city FROM students s JOIN schools k ON s.school_id=k.school_id"
        result = generate(sql, "", self.schema, error("no such column: s.city"), {})
        self.assertEqual(len(result), 1)
        self.assertEqual(parse_one(result[0].sql).expressions[0].table, "k")

    def test_unique_strong_spelling_in_qualified_table(self):
        result = generate("SELECT s.full_nam FROM students s", "", self.schema,
                          error("no such column: s.full_nam"), {})
        self.assertEqual(len(result), 1)
        self.assertEqual(parse_one(result[0].sql).expressions[0].name, "full_name")

    def test_spelling_tie_is_not_guessed(self):
        schema = [table("people", [("first_name", "TEXT"), ("first_names", "TEXT")])]
        result = generate("SELECT first_nam FROM people", "", schema,
                          error("no such column: first_nam"), {})
        self.assertEqual(result, [])

    def test_adds_fk_join_and_executes_correct_relationship(self):
        sql = "SELECT s.full_name FROM students s WHERE city = 'Paris'"
        result = generate(sql, "", self.schema, error("no such column: city"), {})
        self.assertEqual(len(result), 1)
        self.assertEqual(len(parse_one(result[0].sql).args["joins"]), 1)
        with closing(sqlite3.connect(":memory:")) as connection:
            connection.executescript("""
                CREATE TABLE students(student_id INTEGER, full_name TEXT, school_id INTEGER);
                CREATE TABLE schools(school_id INTEGER, city TEXT);
                INSERT INTO students VALUES(1,'Ada',10),(2,'Bo',20);
                INSERT INTO schools VALUES(10,'Paris'),(20,'Tokyo');
            """)
            self.assertEqual(connection.execute(result[0].sql).fetchall(), [("Ada",)])

    def test_join_preserves_existing_unqualified_shared_column(self):
        sql = "SELECT school_id FROM students WHERE city = 'Paris'"
        result = generate(sql, "", self.schema, error("no such column: city"), {})
        self.assertEqual(len(result), 1)
        projection = parse_one(result[0].sql).expressions[0]
        self.assertEqual(projection.table, "students")

    def test_unique_shared_non_generic_key_without_fk(self):
        schema = [table("teachers", [("first_name", "TEXT"), ("classroom", "INTEGER")]),
                  table("pupils", [("classroom", "INTEGER"), ("grade", "INTEGER")])]
        result = generate("SELECT first_name FROM teachers WHERE grade=1", "", schema,
                          error("no such column: grade"), {})
        self.assertEqual(len(result), 1)
        self.assertIn("inferred", result[0].reason)
        self.assertLess(result[0].priority, 88)

    def test_generic_id_overlap_does_not_justify_join(self):
        schema = [table("teachers", [("id", "INTEGER"), ("first_name", "TEXT")]),
                  table("pupils", [("id", "INTEGER"), ("grade", "INTEGER")])]
        result = generate("SELECT first_name FROM teachers WHERE grade=1", "", schema,
                          error("no such column: grade"), {})
        self.assertEqual(result, [])

    def test_two_fk_relationships_are_not_arbitrarily_chosen(self):
        schema = [table("orders", [("billing_id", "INTEGER"), ("shipping_id", "INTEGER")],
                        [{"table": "addresses", "from": "billing_id", "to": "address_id"},
                         {"table": "addresses", "from": "shipping_id", "to": "address_id"}]),
                  table("addresses", [("address_id", "INTEGER"), ("city", "TEXT")])]
        result = generate("SELECT city FROM orders", "", schema,
                          error("no such column: city"), {})
        self.assertEqual(result, [])

    def test_ambiguous_column_has_separate_checkable_owners(self):
        sql = "SELECT school_id FROM students s JOIN schools k ON s.school_id=k.school_id"
        result = generate(sql, "", self.schema, error("ambiguous column name: school_id"), {})
        self.assertEqual(len(result), 2)
        owners = {parse_one(item.sql).expressions[0].table for item in result}
        self.assertEqual(owners, {"s", "k"})

    def test_subquery_scope_is_skipped(self):
        sql = "SELECT city FROM (SELECT full_name FROM students) x"
        self.assertEqual(generate(sql, "", self.schema, error("no such column: city"), {}), [])


if __name__ == "__main__":
    unittest.main()
