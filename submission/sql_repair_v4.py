"""Evidence from question wording, public headers, schema and actual checks."""

import re

from sqlglot import exp
from sql_repair_v2.agent import hint_candidates
from sql_repair_v2.aggregation_rules import _terms
from sql_repair_v2.common import make_candidate, parse_select, sql_key
from sql_repair_v3.rules import _rebuild_projection


def _tables(tree):
    source = tree.args.get("from")
    if source is None:
        return []
    tables = [source.this] + [join.this for join in tree.args.get("joins", [])]
    if any(not isinstance(t, exp.Table) or t.db or t.catalog for t in tables):
        return []
    return tables


def _single_table(tree, labels, catalog, question):
    tables = _tables(tree)
    if not tables or len({t.name.lower() for t in tables}) != len(tables):
        return None
    # An ON filter, a non-equality join or an outer join has additional semantics.
    for join in tree.args.get("joins", []):
        on = join.args.get("on")
        if (join.side or not isinstance(on, exp.EQ)
                or not all(isinstance(x, exp.Column) for x in (on.this, on.expression))):
            return None
    terms = _terms(question)
    choices = []
    for name, columns in catalog.items():
        source = next((t for t in tables if t.name.lower() == name), None)
        if len(tables) == 1 and source is not None:
            continue
        # A replacement outside the draft needs explicit question support.
        if source is None and not (_terms(name) & terms):
            continue
        if any((_terms(t.name) - _terms(name)) & terms for t in tables if t is not source):
            continue
        table = source if source is not None else exp.Table(this=exp.to_identifier(name, quoted=True))
        alias = table.alias_or_name
        fixed = _rebuild_projection(tree, labels, {alias: columns})
        if fixed is None:
            continue
        fixed.set("from", exp.From(this=table.copy()))
        fixed.set("joins", [])
        # Require every clause to survive, including the owner of each qualified
        # predicate. Moving a wrong-table draft is safe to try only if its
        # filters can all bind on the explicitly requested replacement.
        clauses = [v for k, v in fixed.args.items()
                   if k not in {"expressions", "from"} and isinstance(v, exp.Expression)]
        if any(term.unnest().is_int for key in ("group", "order") if fixed.args.get(key)
               for item in fixed.args[key].expressions
               for term in [item.this if isinstance(item, exp.Ordered) else item]):
            continue
        refs = [col for clause in clauses for col in clause.find_all(exp.Column)]
        allowed = {alias.lower()} if source is not None else {t.alias_or_name.lower() for t in tables}
        if any(col.name.lower() not in columns or (col.table and col.table.lower() not in allowed)
               for col in refs):
            continue
        for col in refs:
            col.set("table", exp.to_identifier(alias, quoted=True))
        choices.append(fixed)
    return choices[0] if len(choices) == 1 else None


def joint_repairs(observation, schema):
    history = observation["history"]
    checked = {e["sql"] for e in history if e["tool"] == "check"}
    sources = dict.fromkeys([*(hint_candidates(history) or []), observation["issue_sql"]])
    seen = {sql_key(sql) for sql in checked}
    catalog = {t["name"].lower(): {col["name"].lower() for col in t["columns"]} for t in schema}
    proposals = []
    for sql in sources:
        tree = parse_select(sql)
        if tree is None or sql not in checked:
            continue
        fixed = _single_table(tree, observation["example"]["columns"], catalog,
                              observation["task"]["question"])
        if fixed is not None:
            candidate = make_candidate(fixed, "joint", "Single table supports headers and clauses", 99)
            if candidate and sql_key(candidate.sql) not in seen:
                proposals.append(candidate)
                seen.add(sql_key(candidate.sql))
    return proposals


def _conditions(tree):
    where = tree.args.get("where")
    if where is None:
        return {}
    nodes = where.this.flatten() if isinstance(where.this, exp.And) else [where.this]
    return {node.sql(dialect="sqlite"): node for node in nodes}


def _comparison_tree(sql):
    tree = parse_select(sql)
    if tree is None:
        return None
    tables = _tables(tree)
    names = {t.alias_or_name.lower(): t.name.lower() for t in tables}
    if not names or len(set(names.values())) != len(tables):
        return None
    for col in tree.find_all(exp.Column):
        owner = names.get(col.table.lower())
        if owner:
            col.set("table", exp.to_identifier(owner))
    for table in tables:
        table.set("this", exp.to_identifier(table.name.lower()))
        table.set("alias", None)
    return tree


def _literal_support(node, question):
    """Classify only simple column/literal comparisons. None means insufficient evidence."""
    if not isinstance(node, (exp.EQ, exp.GT, exp.GTE, exp.LT, exp.LTE, exp.NEQ)):
        return None
    column, value = node.this, node.expression
    if not isinstance(column, exp.Column) or not isinstance(value, (exp.Literal, exp.Boolean)):
        return None
    terms = _terms(question)
    words = _terms(column.name)
    if isinstance(value, exp.Boolean):
        # For role flags like if_affirmative_win, the final word qualifies the role.
        tail = re.split(r"[_\W]+", column.name.lower())[-1]
        if tail in {"win", "won", "winner"}:
            return bool(terms & {"win", "won", "winning", "winner", "victory", "victorious", "lost", "lose", "defeat", "defeated", "beat"})
        return None
    literal = str(value.this)
    named = re.search(r"(?<!\w)" + re.escape(literal) + r"(?!\w)", question, re.I)
    if named:
        return True if words & terms else None
    if value.is_number and literal not in {"0", "1"} and not (words & terms):
        # Numbers can also be implied by expressions like "teenager" or "adult".
        if terms & {"adult", "minor", "teenager", "teen", "child", "senior", "young", "old"}:
            return None
        if not re.search(r"\b(one|two|three|four|five|six|seven|eight|nine|ten|hundred|thousand|million|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)\b", question, re.I):
            return False
    return None


def select_empty_result(observation, selected):
    passed = [e["sql"] for e in observation["history"] if e["tool"] == "check"
              and e["observation"].get("ok") and e["observation"].get("matches_example")]
    if selected not in passed or len(passed) < 2:
        return selected
    original = _comparison_tree(selected)
    if original is None:
        return selected
    skeleton = original.copy()
    skeleton.set("where", None)
    predicates = _conditions(original)
    question = observation["task"]["question"]
    for sql in passed:
        if sql == selected:
            continue
        alternative = _comparison_tree(sql)
        if alternative is None:
            continue
        other = _conditions(alternative)
        alternative.set("where", None)
        if skeleton != alternative:
            continue
        removed, added = predicates.keys() - other.keys(), other.keys() - predicates.keys()
        unsupported = all(_literal_support(predicates[k], question) is False for k in removed)
        supported = all(_literal_support(other[k], question) is True for k in added)
        if (removed or added) and unsupported and supported:
            return sql
    return selected
