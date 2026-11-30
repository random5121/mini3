"""Generate SELECT candidates from public headers, question cues and schema."""

import itertools
import re

import sqlglot
from sqlglot import exp
from sqlglot.errors import SqlglotError
from sql_repair_v2.common import make_candidate, parse_select, sql_key
from sql_repair_v2.example_rules import _UNIQUE
from sql_repair_v3.rules import _AGGREGATE_HEADER, _header_expression
from sql_repair_v5 import _projection_name, _bounds
from sql_repair_v6 import _column


def words(text):
    tokens = re.findall(r"[a-z]+", re.sub(r"([a-z])([A-Z])", r"\1 \2", text).lower())
    return {w[:-3] + "y" if w.endswith("ies") else w[:-1] if w.endswith("s") and
            not w.endswith(("ss", "us")) else w for w in tokens} - {"of", "the", "in", "a", "id"}


def _header(label):
    label = label.strip()
    if re.fullmatch(r"[a-zA-Z_]\w*", label):
        return label.lower()
    match = _AGGREGATE_HEADER.fullmatch(label)
    return match.group(3).lower() if match else None


def _simple_sql(query):
    proposal = make_candidate(query, "synthesis", "Schema-grounded candidate", 0)
    return proposal.sql if proposal else None


def _read_tree(sql):
    try:
        return sqlglot.parse_one(sql, read="sqlite")
    except (SqlglotError, ValueError, RecursionError):
        return None


def _predicates(tree, graph, question):
    """Recover literal comparisons, even from a draft with a wrong FROM clause."""
    aliases = {t.alias_or_name.lower(): t.name.lower() for t in tree.find_all(exp.Table)}
    result = {}
    for comparison in tree.walk():
        if not isinstance(comparison, (exp.EQ, exp.NEQ, exp.GT, exp.GTE, exp.LT, exp.LTE, exp.In)):
            continue
        col = comparison.this
        if not isinstance(col, exp.Column):
            continue
        values = comparison.expressions if isinstance(comparison, exp.In) else [comparison.expression]
        for val in values:
            if not isinstance(val, exp.Literal) or not re.search(
                    r"(?<!\w)" + re.escape(val.this) + r"(?!\w)", question, re.I):
                continue
            owner = aliases.get(col.table.lower())
            owners = [t for t, cols in graph.columns.items() if col.name.lower() in cols]
            if owner in owners:
                owners = [owner]
            else:
                local = [t for t in owners if t in aliases.values()]
                owners = local or owners
            if len(owners) == 1:
                kind = exp.EQ if isinstance(comparison, exp.In) else type(comparison)
                pred = kind(this=_column(owners[0], col.name), expression=val.copy())
                result[pred.sql()] = (owners[0], pred)
    return list(result.values())


def _grouping(question):
    q = question.lower()
    frequency = re.search(r"most common|most popular|most frequent|fewest|(?:least|most|largest|greatest|smallest|highest|lowest|maximum|minimum) (?:number|count)", q)
    if frequency:
        return "low" if re.search(r"fewest|least|smallest|lowest|minimum", frequency[0]) else "high"
    return None


def _ordering(question, graph, tables):
    match = re.search(r"\b(?:order(?:ed)?|sort(?:ed)?|rank(?:ed)?)\b.{0,45}?\bby\b(.+)", question, re.I)
    if not match:
        return None
    terms = words(match[1])
    ranked = []
    for table in tables:
        for col in sorted(graph.columns[table]):
            name = words(col)
            if name and name <= terms:
                ranked.append((len(name), table, col))
    ranked.sort(reverse=True)
    if not ranked or (len(ranked) > 1 and ranked[0][0] == ranked[1][0]):
        return False
    _, table, col = ranked[0]
    return exp.Ordered(this=_column(table, col), desc=bool(re.search("descend|decreas", question, re.I)))


def synthesis(observation, graph, protected=False):
    question = observation["task"]["question"]
    terms = words(question)
    labels = observation["example"]["columns"]
    fields = [_header(label) for label in labels]
    if not fields or None in fields or len(fields) > 8:
        return []
    checked = [e["sql"] for e in observation["history"] if e["tool"] == "check"]
    trees = [t for sql in checked if (t := _read_tree(sql)) is not None]
    mentioned = {t.name.lower() for tree in trees for t in tree.find_all(exp.Table)}
    mentions = {t: len(words(t) & terms) for t in graph.columns}
    choices = []
    for field in fields:
        if field == "*":
            choices.append([None])
            continue
        owners = [t for t, cols in graph.columns.items() if field in cols]
        owners.sort(key=lambda t: (mentions[t], t in mentioned), reverse=True)
        if not owners:
            return []
        choices.append(owners[:3])

    predicates = [_predicates(tree, graph, question) for tree in trees]
    neg = bool(re.search(r"\b(?:never|without|no|not (?:have|in|any|used|on)|don't|doesn't)\b", question, re.I))
    both = bool(re.search(r"\bboth\b", question, re.I))
    grouped = _grouping(question)
    if protected and re.search(r"\bmost (?:often|frequently)\b", question, re.I):
        grouped = "high"
    number_words = dict(zip("one two three four five six seven eight nine ten".split(), range(1, 11)))
    numeric_q = re.sub(r"\b(" + "|".join(number_words) + r")\b",
                       lambda m: str(number_words[m[0]]), question.lower())
    bounds = _bounds(numeric_q)
    count_bound = next(iter(bounds.items())) if len(bounds) == 1 and (
        re.search(r"\b(?:records?|times|distinct|number|count)\b", numeric_q)
        or any(t.find(exp.Having) is not None for t in trees)) else None
    count_result = any(label.lower().startswith("count(") for label in labels)
    proposals = {}

    def add(query, score):
        sql = query.sql(dialect="sqlite")
        if len(sql.encode("utf8")) <= 16000:
            proposals[sql] = max(score, proposals.get(sql, -1000))

    for owners in itertools.islice(itertools.product(*choices), 32):
        projected = [t for t in dict.fromkeys(owners) if t]
        select = [(_header_expression(label, {owner: graph.columns[owner]}) if owner else
                   exp.Count(this=exp.Star())) for label, owner in zip(labels, owners)]
        if any(item is None for item in select):
            continue
        keys = [item for item in select if isinstance(item, exp.Column)]
        best_tables = sorted(graph.columns, key=lambda t: (mentions[t], t in mentioned), reverse=True)
        bases = [projected] if projected else [[t] for t in best_tables[:3]]
        for base in bases:
            named = [t for t in best_tables if t not in base and mentions[t]
                     and words(t) <= terms and t in mentioned]
            # Try the observed predicates together, with and without a question-named relation.
            for filters in [*predicates, []]:
                for extra in [[], *[[t] for t in named[:2]]]:
                    tables = list(dict.fromkeys(base + [t for t, _ in filters] + extra))
                    query = graph.joined(tables)
                    if query is None:
                        continue
                    query.set("expressions", [x.copy() for x in select])
                    if _UNIQUE.search(question) and not count_result:
                        query.set("distinct", exp.Distinct())
                    score = sum(min(2, mentions[t]) for t in tables) + 3 * len(filters)
                    if filters:
                        conds = [p.copy() for _, p in filters]
                        if both and len(conds) == 2 and all(isinstance(c, exp.EQ) for c in conds):
                            if conds[0].this == conds[1].this and conds[0].expression != conds[1].expression:
                                add(exp.Intersect(this=query.where(conds[0]), expression=query.where(conds[1]),
                                                  distinct=True), score + 15)
                        combine = exp.or_ if re.search(r"\bor\b", question, re.I) else exp.and_
                        query = query.where(combine(*conds))
                    if neg and (filters or extra) and keys and len(keys) == len(select):
                        universe = graph.joined(base)
                        if universe is not None:
                            universe.set("expressions", [x.copy() for x in select])
                            add(exp.Except(this=universe, expression=query.copy(), distinct=True), score + 12)
                    if keys and (count_result or grouped or count_bound):
                        query = query.group_by(*(k.copy() for k in keys))
                        if count_bound:
                            number, op = count_bound
                            query = query.having(op(this=exp.Count(this=exp.Star()),
                                                    expression=exp.Literal.number(number)))
                        if grouped:
                            n = re.search(r"\btop\s+(\d+)\b", question, re.I)
                            query = query.order_by(exp.Ordered(this=exp.Count(this=exp.Star()),
                                                               desc=grouped == "high")).limit(int(n[1]) if n else 1)
                        score += 8
                    if protected and not grouped:
                        order = _ordering(question, graph, tables)
                        if order is False:
                            continue
                        if order is not None:
                            query = query.order_by(order)
                    add(query, score)
    seen = {sql_key(sql) for sql in checked}
    return [sql for sql in sorted(proposals, key=proposals.get, reverse=True) if sql_key(sql) not in seen]


def audit_projection(sql, labels, schema=None):
    tree = parse_select(sql)
    if tree is None or len(tree.expressions) != len(labels):
        return None
    target = [l.lower().replace(" ", "") for l in labels]
    nodes = tree.expressions
    actual = [_projection_name(item) for item in nodes]
    if actual == target or any(k in tree.args and tree.args[k] and any(
            n.is_int for n in tree.args[k].find_all(exp.Literal)) for k in ("order", "group")):
        return None
    catalog = {t["name"].lower(): {c["name"].lower() for c in t["columns"]} for t in schema or []}
    bindings = {t.alias_or_name: catalog[t.name.lower()] for t in tree.find_all(exp.Table)
                if t.name.lower() in catalog}
    output = []
    for i, (label, key) in enumerate(zip(labels, target)):
        if actual[i] == key:
            output.append(nodes[i].copy())
        elif actual.count(key) == 1:
            output.append(nodes[actual.index(key)].copy())
        else:
            expr = _header_expression(label, bindings)
            if expr is None:
                return None
            if nodes[i].alias:
                expr = exp.alias_(expr, nodes[i].alias, quoted=True)
            output.append(expr)
    if (not tree.args.get("group") and any(n.find(exp.AggFunc) for n in output)
            and any(isinstance(n.unalias(), exp.Column) for n in output)):
        return None
    tree.set("expressions", output)
    return _simple_sql(tree)


def audit_candidates(sql, observation, schema, mode=True):
    projected = None if mode == "distinct" else audit_projection(sql, observation["example"]["columns"], schema)
    tree = parse_select(projected or sql)
    candidates = []
    if (mode != "projection" and tree is not None and tree.args.get("distinct")
            and not _UNIQUE.search(observation["task"]["question"])):
        tree.set("distinct", None)
        candidates.append(_simple_sql(tree))
    if projected:
        candidates.append(projected)
    return [s for s in candidates if s]
