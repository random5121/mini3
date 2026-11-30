import sqlite3
import unittest

import sqlglot
from sqlglot import exp

from sql_repair_v2.negation_rules import generate


SCHEMA = [
    {"name": "product", "columns": [{"name": name} for name in ("id", "name", "active")]},
    {"name": "product_browser", "columns": [{"name": name} for name in ("product_id", "browser_id")]},
    {"name": "browser", "columns": [{"name": name} for name in ("id", "name")]},
    {"name": "support", "columns": [{"name": name} for name in ("product_id", "browser")]},
]


class NegationRulesTests(unittest.TestCase):
    def setUp(self):
        self.connection = sqlite3.connect(":memory:")
        self.addCleanup(self.connection.close)
        self.connection.executescript(
            """
            CREATE TABLE product(id INTEGER PRIMARY KEY, name TEXT, active INTEGER);
            CREATE TABLE product_browser(product_id INTEGER, browser_id INTEGER);
            CREATE TABLE browser(id INTEGER PRIMARY KEY, name TEXT);
            CREATE TABLE support(product_id INTEGER, browser TEXT);
            INSERT INTO product VALUES
              (1, 'both', 1), (2, 'chrome', 1), (3, 'unlinked', 1),
              (4, 'opera', 1), (5, 'null', 1), (6, 'inactive', 0);
            INSERT INTO browser VALUES (10, 'Opera'), (20, 'Chrome'), (30, NULL);
            INSERT INTO product_browser VALUES (1,10),(1,20),(2,20),(4,10),(5,30);
            INSERT INTO support VALUES (1,'Opera'),(1,'Chrome'),(2,'Chrome'),(4,'Opera'),(5,NULL);
            """
        )

    def candidates(self, sql, question="Which active products do not support Opera?"):
        return generate(sql, question, SCHEMA, {}, {})

    def test_chain_excludes_both_and_keeps_unlinked_and_null(self):
        source = (
            "SELECT p.name FROM product p "
            "LEFT JOIN product_browser pb ON p.id=pb.product_id "
            "LEFT JOIN browser b ON pb.browser_id=b.id "
            "WHERE b.name != 'Opera' AND p.active=1 ORDER BY p.name"
        )
        candidates = self.candidates(source)
        self.assertEqual(len(candidates), 1)
        result = self.connection.execute(candidates[0].sql).fetchall()
        self.assertEqual(result, [("chrome",), ("null",), ("unlinked",)])
        self.assertIn(("both",), self.connection.execute(source).fetchall())
        tree = sqlglot.parse_one(candidates[0].sql, read="sqlite")
        self.assertFalse(tree.args.get("joins"))
        self.assertIsNotNone(tree.find(exp.Exists))
        self.assertEqual(candidates[0].family, "negation")

    def test_single_join_not_equality_keeps_outer_filter_and_order_alias(self):
        source = (
            "SELECT p.name AS label FROM product p INNER JOIN support s "
            "ON p.id=s.product_id WHERE NOT(s.browser='Opera') "
            "AND p.active=1 ORDER BY label"
        )
        candidates = self.candidates(source)
        self.assertEqual(len(candidates), 1)
        self.assertEqual(
            self.connection.execute(candidates[0].sql).fetchall(),
            [("chrome",), ("null",), ("unlinked",)],
        )

    def test_reversed_inequality_is_supported(self):
        source = (
            "SELECT p.id FROM product p JOIN support s ON p.id=s.product_id "
            "WHERE 'Opera'<>s.browser AND p.active=1 ORDER BY p.id"
        )
        candidates = self.candidates(source, "List products without Opera support.")
        self.assertEqual(len(candidates), 1)
        self.assertEqual(self.connection.execute(candidates[0].sql).fetchall(), [(2,), (3,), (5,)])

    def test_unqualified_column_is_qualified_before_correlating(self):
        source = (
            "SELECT p.id FROM product p JOIN support s ON p.id=product_id "
            "WHERE browser<>'Opera' AND active=1 ORDER BY p.id"
        )
        candidates = self.candidates(source)
        self.assertEqual(len(candidates), 1)
        self.assertEqual(self.connection.execute(candidates[0].sql).fetchall(), [(2,), (3,), (5,)])

    def test_positive_or_unrelated_negative_question_does_not_trigger(self):
        source = (
            "SELECT p.id FROM product p JOIN support s ON p.id=s.product_id "
            "WHERE s.browser<>'Opera'"
        )
        for question in (
            "Which products support browsers other than Opera?",
            "Which products are not active and support Opera?",
            "Which products do not support Chrome?",
        ):
            with self.subTest(question=question):
                self.assertEqual(self.candidates(source, question), [])

    def test_unsafe_query_shapes_are_skipped(self):
        sources = [
            "SELECT * FROM product p JOIN support s ON p.id=s.product_id WHERE s.browser<>'Opera'",
            "SELECT s.browser FROM product p JOIN support s ON p.id=s.product_id WHERE s.browser<>'Opera'",
            "SELECT p.id FROM product p JOIN support s ON p.id=s.product_id WHERE s.browser<>'Opera' OR p.active=1",
            "SELECT p.id FROM product p JOIN support s ON p.id=s.product_id WHERE s.browser<>'Opera' AND s.browser<>'Chrome'",
            "SELECT p.id FROM product p JOIN support s ON p.id=s.product_id WHERE s.browser<>'Opera' ORDER BY s.browser",
            "SELECT COUNT(*) FROM product p JOIN support s ON p.id=s.product_id WHERE s.browser<>'Opera'",
            "SELECT p.id FROM product p RIGHT JOIN support s ON p.id=s.product_id WHERE s.browser<>'Opera'",
            "SELECT p.id FROM product p JOIN support s ON p.id>s.product_id WHERE s.browser<>'Opera'",
            "SELECT p.id FROM product p JOIN product_browser pb ON p.id=pb.product_id JOIN browser b ON p.id=b.id WHERE b.name<>'Opera'",
        ]
        for source in sources:
            with self.subTest(source=source):
                self.assertEqual(self.candidates(source), [])


if __name__ == "__main__":
    unittest.main()
