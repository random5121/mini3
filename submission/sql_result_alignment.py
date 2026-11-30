"""Infer projection and ordering repairs from complete, checked public rows."""
from collections import Counter
from itertools import product

from sqlglot import exp
from sql_repair_v7 import _read_tree


def result_edits(sql, actual, expected, ordered):
    if not actual.get("ok") or actual.get("truncated") or expected.get("truncated"):
        return
    rows = [tuple(r) for r in actual["rows"]]
    target = [tuple(r) for r in expected["rows"]]
    if not rows or not target or len(target) > len(rows):
        return
    tree = _read_tree(sql)
    if not isinstance(tree, exp.Select) or len(tree.selects) != len(rows[0]):
        return
    # A column must explain every observed value. A final whole-row check
    # disambiguates columns with matching marginals but different pairings.
    candidates = []
    for col in zip(*target):
        options = [j for j, values in enumerate(zip(*rows)) if set(values) == set(col)]
        if not options:
            return
        candidates.append(options)
    size = 1
    for options in candidates:
        size *= len(options)
    if size > 80:
        return
    for indices in product(*candidates):
        if len(set(indices)) != len(indices):
            continue
        aligned = [tuple(r[j] for j in indices) for r in rows]
        fixed = tree.copy()
        if indices != tuple(range(len(tree.selects))):
            if any(clause and any(n.is_int for n in clause.find_all(exp.Literal))
                   for clause in (tree.args.get("group"), tree.args.get("order"))):
                continue
            fixed.set("expressions", [tree.selects[j].copy() for j in indices])
        if len(target) < len(aligned):
            if len(set(target)) != len(target) or set(aligned) != set(target):
                continue
            fixed.set("distinct", exp.Distinct())
            aligned = list(dict.fromkeys(aligned))
        if Counter(aligned) != Counter(target):
            continue
        if ordered and aligned != target:
            order = fixed.args.get("order")
            if aligned[::-1] != target or not order or fixed.args.get("limit"):
                continue
            for item in order.expressions:
                item.set("desc", not item.args.get("desc"))
                item.set("nulls_first", not item.args.get("nulls_first"))
        if fixed != tree:
            yield fixed.sql(dialect="sqlite")
