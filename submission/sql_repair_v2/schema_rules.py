"""Error-driven column ownership, spelling, and direct missing-JOIN repairs.

All identifiers come from the tool-provided schema. No benchmark files or
database connections are used. Inferred shared-key joins are intentionally
weaker than declared foreign-key joins and remain candidates for real checking.
"""

import re
from difflib import SequenceMatcher

from sqlglot import exp

from sql_repair_v2.common import make_candidate, parse_select


def _columns(table):
    return {column["name"].casefold(): column for column in table["columns"]}


def _bindings(tree, catalog):
    bindings = {}
    for node in tree.find_all(exp.Table):
        table = catalog.get(node.name.casefold())
        if table is None or node.args.get("db") or node.args.get("catalog"):
            return {}
        alias = node.alias_or_name
        if alias.casefold() in bindings:
            return {}
        bindings[alias.casefold()] = (alias, table)
    return bindings


def _column(name, alias):
    return exp.Column(
        this=exp.to_identifier(name, quoted=True),
        table=exp.to_identifier(alias, quoted=True),
    )


def _rewrite(tree, name, qualifier, replacement_name, alias):
    changed = tree.copy()
    count = 0
    for node in list(changed.find_all(exp.Column)):
        if node.name.casefold() != name.casefold():
            continue
        if node.table.casefold() != qualifier.casefold():
            continue
        node.replace(_column(replacement_name, alias))
        count += 1
    return changed if count else None


def _append(output, tree, reason, priority):
    if tree is not None:
        candidate = make_candidate(tree, "schema", reason, priority)
        if candidate is not None and candidate.sql not in {item.sql for item in output}:
            output.append(candidate)


def _spelling_candidate(name, table):
    """Require a strong, unique match inside one already determined table."""
    normalized = re.sub(r"[^a-z0-9]", "", name.casefold())
    if len(normalized) < 3:
        return None
    scores = []
    for column in table["columns"]:
        other = re.sub(r"[^a-z0-9]", "", column["name"].casefold())
        score = SequenceMatcher(None, normalized, other).ratio()
        scores.append((score, column["name"]))
    scores.sort(reverse=True)
    if not scores or scores[0][0] < 0.84:
        return None
    if len(scores) > 1 and scores[0][0] - scores[1][0] < 0.10:
        return None
    return scores[0][1]


def _affinity(type_name):
    type_name = type_name.upper()
    if "INT" in type_name:
        return "integer"
    if any(part in type_name for part in ("CHAR", "CLOB", "TEXT")):
        return "text"
    if any(part in type_name for part in ("REAL", "FLOA", "DOUB")):
        return "real"
    return "other"


def _join_plan(bindings, target):
    """Return exactly one direct relation; never guess among two FK paths."""
    target_name = target["name"].casefold()
    target_columns = _columns(target)
    declared = set()
    inferred = set()
    generic = {"id", "name", "type", "value", "date", "year", "number", "code"}
    for alias, table in bindings.values():
        present = _columns(table)
        for foreign_key in table.get("foreign_keys", []):
            left = foreign_key.get("from", "").casefold()
            right = foreign_key.get("to", "").casefold()
            if (foreign_key.get("table", "").casefold() == target_name
                    and left in present and right in target_columns):
                declared.add((alias, present[left]["name"], target_columns[right]["name"]))
        for foreign_key in target.get("foreign_keys", []):
            left = foreign_key.get("to", "").casefold()
            right = foreign_key.get("from", "").casefold()
            if (foreign_key.get("table", "").casefold() == table["name"].casefold()
                    and left in present and right in target_columns):
                declared.add((alias, present[left]["name"], target_columns[right]["name"]))

        shared = set(present) & set(target_columns)
        if len(shared) == 1:
            key = next(iter(shared))
            left_column, right_column = present[key], target_columns[key]
            if (key not in generic and len(key) >= 4
                    and _affinity(left_column.get("type", "")) != "other"
                    and _affinity(left_column.get("type", ""))
                    == _affinity(right_column.get("type", ""))):
                inferred.add((alias, left_column["name"], right_column["name"]))

    if len(declared) == 1:
        return (*next(iter(declared)), "declared foreign key", 88)
    if not declared and len(inferred) == 1:
        return (*next(iter(inferred)), "unique compatible shared key (inferred)", 62)
    return None


def _preserve_existing_bindings(tree, bindings, target):
    """Adding a table must not make formerly unique shared columns ambiguous."""
    target_columns = _columns(target)
    for node in list(tree.find_all(exp.Column)):
        if node.table or node.name.casefold() not in target_columns:
            continue
        owners = [(alias, table) for alias, table in bindings.values()
                  if node.name.casefold() in _columns(table)]
        if len(owners) == 1:
            alias, table = owners[0]
            node.replace(_column(_columns(table)[node.name.casefold()]["name"], alias))


def generate(sql, question, schema, feedback, example):
    """Propose fixes only after SQLite reports a concrete column error.

    Supports a single SELECT scope. Ambiguous columns yield at most two
    schema-supported alternatives, which must be distinguished by tool feedback.
    Missing tables, multi-hop joins, composite FKs, and semantic column synonyms
    are outside this conservative first implementation.
    """
    error = feedback.get("error") or {}
    message = error.get("message", "") if isinstance(error, dict) else ""
    match = re.search(r"(no such column|ambiguous column name):\s*(.+)", message, re.I)
    if not match:
        return []
    tree = parse_select(sql)
    if tree is None:
        return []
    token = match.group(2).strip().rstrip(";")
    pieces = [part.strip('`"[] ') for part in token.split(".")]
    if len(pieces) not in (1, 2):
        return []
    name = pieces[-1]
    qualifier = pieces[0] if len(pieces) == 2 else ""
    if not any(node.name.casefold() == name.casefold()
               and node.table.casefold() == qualifier.casefold()
               for node in tree.find_all(exp.Column)):
        return []

    catalog = {table["name"].casefold(): table for table in schema}
    bindings = _bindings(tree, catalog)
    if not bindings:
        return []
    owners = [(alias, table) for alias, table in bindings.values()
              if name.casefold() in _columns(table)]
    output = []
    ambiguous = match.group(1).casefold().startswith("ambiguous")

    # A physical table name used after AS must be replaced by its actual alias.
    physical = [(alias, table) for alias, table in owners
                if qualifier and table["name"].casefold() == qualifier.casefold()]
    if len(physical) == 1:
        owners = physical
    if owners and (len(owners) == 1 or ambiguous):
        for alias, table in owners[:2]:
            correct_name = _columns(table)[name.casefold()]["name"]
            if alias.casefold() == qualifier.casefold() and correct_name == name:
                continue
            _append(output, _rewrite(tree, name, qualifier, correct_name, alias),
                    f"SQLite column error; {table['name']}.{correct_name} exists in scope",
                    95 if len(owners) == 1 else 65)
        if output:
            return output

    if ambiguous:
        return []

    # Match spelling only within an explicitly qualified table or a sole source.
    constrained = bindings.get(qualifier.casefold()) if qualifier else None
    if constrained is None and not qualifier and len(bindings) == 1:
        constrained = next(iter(bindings.values()))
    if constrained is not None:
        alias, table = constrained
        correct_name = _spelling_candidate(name, table)
        if correct_name is not None and correct_name.casefold() != name.casefold():
            _append(output, _rewrite(tree, name, qualifier, correct_name, alias),
                    f"SQLite column error; unique strong spelling match in {table['name']}", 78)

    # Missing JOIN: require an exact column owner and one unambiguous direct link.
    present_names = {table["name"].casefold() for _, table in bindings.values()}
    missing_owners = [table for table in schema
                      if table["name"].casefold() not in present_names
                      and name.casefold() in _columns(table)]
    qualified_owners = [table for table in missing_owners
                        if qualifier and table["name"].casefold() == qualifier.casefold()]
    if len(qualified_owners) == 1:
        missing_owners = qualified_owners
    if len(missing_owners) != 1:
        return output
    target = missing_owners[0]
    plan = _join_plan(bindings, target)
    if plan is None:
        return output
    left_alias, left_name, right_name, evidence, priority = plan
    target_alias = target["name"]
    while target_alias.casefold() in bindings:
        target_alias = "repair_" + target_alias
    target_node = exp.Table(this=exp.to_identifier(target["name"], quoted=True))
    if target_alias != target["name"]:
        target_node.set("alias", exp.TableAlias(this=exp.to_identifier(target_alias, quoted=True)))
    changed = _rewrite(tree, name, qualifier, _columns(target)[name.casefold()]["name"], target_alias)
    if changed is not None:
        _preserve_existing_bindings(changed, bindings, target)
        changed = changed.join(
            target_node,
            on=exp.EQ(this=_column(left_name, left_alias), expression=_column(right_name, target_alias)),
            join_type="INNER",
        )
        _append(output, changed,
                f"Missing column uniquely owned by {target['name']}; JOIN via {evidence}", priority)
    return output
