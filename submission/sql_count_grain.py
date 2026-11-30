"""Distinguish a frequency of attribute values from a count of joined records."""
import re

from sqlglot import exp
from sql_repair_v6 import _column
from sql_repair_v7 import _grouping, _read_tree, words


def membership_edit(tree, question, schema):
    if not re.search(r"\b(who|which|that|with|having)\b", question):
        return
    if any(tree.args.get(k) for k in ("where", "group", "having", "order", "limit")):
        return
    joins = tree.args.get("joins") or []
    if len(joins) != 1 or joins[0].side or len(tree.selects) != 1:
        return
    parent, child = tree.args["from"].this, joins[0].this
    on = joins[0].args.get("on")
    agg = tree.selects[0].unalias()
    if not (isinstance(parent, exp.Table) and isinstance(child, exp.Table)
            and isinstance(on, exp.EQ) and isinstance(agg, (exp.Avg, exp.Sum))
            and isinstance(agg.this, exp.Column)):
        return
    if agg.this.table and agg.this.table.lower() != parent.alias_or_name.lower():
        return
    if not all(isinstance(k, exp.Column) for k in (on.this, on.expression)):
        return
    keys = {k.table.lower(): k.name.lower() for k in (on.this, on.expression)}
    pkey, ckey = keys.get(parent.alias_or_name.lower()), keys.get(child.alias_or_name.lower())
    catalog = {t["name"].lower(): t for t in schema}
    if not any(c["name"].lower() == agg.this.name.lower()
               for c in catalog.get(parent.name.lower(), {}).get("columns", [])):
        return
    if not any(f["table"].lower() == parent.name.lower() and (f["from"] or "").lower() == ckey
               and (f["to"] or "").lower() == pkey
               for f in catalog.get(child.name.lower(), {}).get("foreign_keys", [])):
        return
    fixed = tree.copy()
    fixed.set("joins", None)
    inside = exp.select(exp.Literal.number(1)).from_(child.copy()).where(on.copy())
    yield fixed.where(exp.Exists(this=inside)).sql(dialect="sqlite")


def grain_edit(sql, question, schema):
    tree = _read_tree(sql)
    if not isinstance(tree, exp.Select) or not tree.args.get("from"):
        return
    yield from membership_edit(tree, question, schema)
    joins = tree.args.get("joins") or []
    if len(joins) != 1 or not tree.args.get("group") or tree.args.get("where"):
        return
    join = joins[0]
    tables = [tree.args["from"].this, join.this]
    if join.side or not all(isinstance(t, exp.Table) for t in tables):
        return
    owners = {t.alias_or_name.lower(): t.name.lower() for t in tables}
    if len(owners) != 2:
        return
    columns = {t["name"].lower(): {c["name"].lower() for c in t["columns"]} for t in schema}
    items = [n.unalias() for n in tree.selects]
    if not items or not all(isinstance(n, exp.Column) for n in items):
        return
    order = tree.args.get("order")
    if not order or len(order.expressions) != 1 or not _grouping(question) or not tree.args.get("limit"):
        return
    if not isinstance(order.expressions[0].this, exp.Count) or tree.args.get("having"):
        return
    terms = words(question)
    for alias, owner in owners.items():
        if not all(n.name.lower() in columns.get(owner, ()) and
                   (not n.table or n.table.lower() == alias) for n in items):
            continue
        other = next(t for a, t in owners.items() if a != alias)
        attributes = set().union(*(words(n.name) for n in items))
        if not (attributes & terms) or (words(other) - words(owner) - attributes) & terms:
            continue
        if not (words(owner) & terms):
            continue
        # The named category is itself stored on the counted population.
        # A second table would weight its values by the number of matches.
        projected = [_column(owner, n.name) for n in items]
        query = exp.select(*projected).from_(exp.Table(this=exp.to_identifier(owner, quoted=True)))
        query = query.group_by(*(n.copy() for n in projected))
        direction = order.expressions[0].copy()
        direction.set("this", exp.Count(this=exp.Star()))
        query = query.order_by(direction)
        query.set("limit", tree.args["limit"].copy())
        yield query.sql(dialect="sqlite")
