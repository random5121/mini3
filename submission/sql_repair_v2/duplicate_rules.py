"""Evidence-gated DISTINCT and joined-entity COUNT repairs."""

import re

from sqlglot import exp

from sql_repair_v2.common import make_candidate, parse_select


def _base_table(tree, schema):
    from_clause = tree.args.get("from") or tree.args.get("from_")
    table = from_clause.this if from_clause else None
    if not isinstance(table, exp.Table):
        return None, None
    metadata = next((item for item in schema
                     if item["name"].casefold() == table.name.casefold()), None)
    return table, metadata


def _word_forms(name):
    words = set(re.findall(r"[a-z]+", name.lower()))
    return words | {word[:-1] for word in words if word.endswith("s")}


def generate(sql, question, schema, feedback, example):
    tree = parse_select(sql)
    if tree is None or not tree.args.get("joins"):
        return []
    if tree.args.get("group") or tree.args.get("having"):
        return []
    if tree.args.get("limit") or tree.args.get("offset"):
        return []
    candidates = []
    question = question.lower()

    # A JOIN may multiply projected entities. Require explicit unique intent or
    # actual duplicate output beyond the public example's complete row count.
    projections = [item.this if isinstance(item, exp.Alias) else item
                   for item in tree.expressions]
    columns_only = all(isinstance(item, exp.Column) and not item.is_star
                       for item in projections)
    rows = feedback.get("rows", []) if feedback.get("ok") else []
    visible_duplicates = any(row in rows[:index] for index, row in enumerate(rows))
    count_excess = (isinstance(example.get("row_count"), int)
                    and feedback.get("row_count", 0) > example["row_count"])
    explicit_unique = bool(re.search(r"\b(distinct|different|unique)\b", question))
    if (columns_only and not tree.args.get("distinct")
            and (explicit_unique or (visible_duplicates and count_excess))):
        fixed = tree.copy()
        fixed.set("distinct", exp.Distinct())
        candidate = make_candidate(
            fixed, "duplicates",
            "JOIN output has repeated projected rows or explicit unique intent",
            86 if explicit_unique else 76,
        )
        if candidate:
            candidates.append(candidate)

    # Count entities only when the question names the base entity and schema
    # proves that a joined equality can repeat that entity's single-column PK.
    table, metadata = _base_table(tree, schema)
    count_question = re.search(r"\b(?:how many|number of|count of)\s+([a-z_]+)", question)
    if table is None or metadata is None or not count_question:
        return candidates
    if not (_word_forms(count_question.group(1)) & _word_forms(metadata["name"])):
        return candidates
    keys = [column["name"] for column in metadata["columns"] if column.get("pk")]
    if len(keys) != 1 or len(projections) != 1:
        return candidates
    count = projections[0]
    if not isinstance(count, exp.Count) or isinstance(count.this, exp.Distinct):
        return candidates
    base_alias = table.alias_or_name
    arg = count.this
    if not (isinstance(arg, exp.Star)
            or (isinstance(arg, exp.Column) and arg.name.casefold() == keys[0].casefold()
                and (not arg.table or arg.table.casefold() == base_alias.casefold()))):
        return candidates
    aliases = {item.alias_or_name.casefold(): item.name.casefold()
               for item in tree.find_all(exp.Table)}
    tables = {item["name"].casefold(): item for item in schema}
    fanout = False
    for join in tree.args.get("joins", []):
        if not join.args.get("on"):
            continue
        for equal in join.args["on"].find_all(exp.EQ):
            for left, right in ((equal.this, equal.expression), (equal.expression, equal.this)):
                if not (isinstance(left, exp.Column) and isinstance(right, exp.Column)):
                    continue
                if left.table.casefold() != base_alias.casefold() or left.name.casefold() != keys[0].casefold():
                    continue
                right_meta = tables.get(aliases.get(right.table.casefold(), ""), {})
                right_keys = [c["name"].casefold() for c in right_meta.get("columns", []) if c.get("pk")]
                # A complete single-column PK equality cannot multiply rows.
                if right_meta and right_keys != [right.name.casefold()]:
                    fanout = True
    if fanout:
        fixed = tree.copy()
        fixed_count = next(fixed.find_all(exp.Count))
        fixed_count.set("this", exp.Distinct(expressions=[exp.column(keys[0], table=base_alias)]))
        candidate = make_candidate(fixed, "duplicates",
                                   "Question counts base entities but JOIN can repeat their PK", 88)
        if candidate:
            candidates.append(candidate)
    return candidates
