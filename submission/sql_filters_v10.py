"""Infer literal bindings even when a named value is absent from the public instance."""

import itertools
import re

from sqlglot import exp
from sql_repair_v2.common import MAX_SQL_BYTES
from sql_repair_v2.example_rules import _UNIQUE
from sql_repair_v2.schema_rules import _affinity
from sql_repair_v3.rules import _header_expression
from sql_repair_v5 import _bounds
from sql_repair_v6 import Relations, _column
from sql_repair_v7 import _header, words


_COMPARISONS = (exp.EQ, exp.NEQ, exp.GT, exp.GTE, exp.LT, exp.LTE, exp.Like)
_COMPLEX = re.compile(r"\b(each|every|both|never|without|most|least common|"
                      r"fewest|highest|lowest|first|last (?:one|record)|average for)\b", re.I)


def _literals(question, trees):
    evidence = {}
    for tree in trees:
        aliases = {t.alias_or_name.lower(): t.name.lower() for t in tree.find_all(exp.Table)}
        for pred in tree.walk():
            if not isinstance(pred, _COMPARISONS) or not isinstance(pred.this, exp.Column):
                continue
            lit = pred.expression
            if not isinstance(lit, exp.Literal):
                continue
            value = lit.this.strip("% ")
            if not value:
                continue
            match = re.search(r"(?<!\w)" + re.escape(value) + r"(?!\w)", question, re.I)
            if match:
                table = aliases.get(pred.this.table.lower(), "")
                evidence.setdefault(match[0], set()).add((table, pred.this.name.lower(), type(pred)))
    # Quoted names may contain punctuation that the draft has split or lost.
    for match in re.finditer(r"""(?<!\w)(["'])(.{1,100}?)\1(?!\w)""", question):
        evidence.setdefault(match[2], set())
    for match in re.finditer(r"(?<![\w.-])\d+(?:\.\d+)?(?![\w.-])", question):
        evidence.setdefault(match[0], set())
    return {v: bindings for v, bindings in evidence.items()
            if not any(v.lower() in longer.lower() and len(v) < len(longer) for longer in evidence)}


def filter_candidates(obs, schema, trees):
    question = obs["task"]["question"]
    if obs["ordered"] or _COMPLEX.search(question):
        return []
    evidence = _literals(question, trees)
    if not 1 <= len(evidence) <= 3:
        return []
    labels = obs["example"]["columns"]
    fields = [_header(h) for h in labels]
    if not fields or None in fields or len(fields) > 5:
        return []
    graph = Relations(schema)
    terms = words(question)
    sources = {t.name.lower() for tree in trees for t in tree.find_all(exp.Table)}
    bounds = _bounds(question)
    possibilities = []
    for value, bindings in evidence.items():
        start = question.casefold().find(value.casefold())
        prefix = question[:start].lower().rstrip(" '\"")
        context = words(" ".join(prefix.split()[-4:]))
        numeric = bool(re.fullmatch(r"\d+(?:\.\d+)?", value))
        negative = re.search(r"\b(not|except|other than|isn't|is not equal to)\s*$", prefix)
        op = bounds.get(value) or (exp.NEQ if negative else exp.EQ)
        kinds = {kind for _, _, kind in bindings}
        if not negative and value not in bounds and len(kinds) == 1:
            kind = next(iter(kinds))
            if kind != exp.Like:
                op = kind
            elif re.search(r"contain|substring|includes?", prefix):
                op = exp.Like
        options = []
        for meta in schema:
            table = meta["name"].lower()
            table_terms = words(table)
            by_part = {}
            for c in meta["columns"]:
                col = c["name"].lower()
                compact = re.sub("[^a-z]", "", col)
                for part, variants in (("first", ("firstname", "fname", "givenname")),
                                       ("last", ("lastname", "lname", "surname", "familyname"))):
                    if any(compact.endswith(label) for label in variants):
                        by_part[part] = col
                affinity = _affinity(c["type"])
                if not numeric and affinity != "text" and not any(col == x[1] for x in bindings):
                    continue
                if (not numeric and (col == "id" or col.endswith("_id"))
                        and not re.search(r"\d", value) and not any(col == x[1] for x in bindings)):
                    continue
                col_terms = words(c["name"])
                specific = col_terms - table_terms
                lexical = min(2, len(specific & terms))
                source = any(col == x[1] for x in bindings)
                # Table words just before a proper name disambiguate columns
                # such as restaurant.name versus restaurant_type.description.
                named = bool(({"name", "title"} & col_terms or col_terms == table_terms)
                             and table_terms and table_terms <= context and not numeric)
                score = (4 * lexical + 3 * len(specific & context) + 6 * named
                         + 3 * source + any((table, col) == x[:2] for x in bindings)
                         + 2 * bool(table_terms & terms) + (table in sources)
                         - 2 * bool(c["pk"] and "id" not in question.lower().split())
                         - 2 * (numeric and affinity == "text"))
                if not (lexical or source or named):
                    continue
                if op == exp.Like:
                    lit = exp.Literal.string("%" + value + "%")
                else:
                    lit = exp.Literal.number(value) if numeric and affinity != "text" else exp.Literal.string(value)
                options.append((score, table, col, op(this=_column(table, col), expression=lit)))
            parts = value.split()
            if (len(parts) == 2 and all(p.isalpha() and p[0].isupper() for p in parts)
                    and set(by_part) == {"first", "last"} and op is exp.EQ):
                expr = exp.and_(*[_column(table, by_part[k]).eq(exp.Literal.string(v))
                                  for k, v in zip(("first", "last"), parts)])
                score = 10 + 3 * len(table_terms & terms) + 2 * (table in sources)
                options.append((score, table, by_part["first"], expr))
        possibilities.append(sorted(options, key=lambda item: (-item[0], item[1], item[2]))[:4])
    owners = []
    for field in fields:
        if field == "*":
            owners.append([None])
        else:
            available = [t for t, cols in graph.columns.items() if field in cols]
            owners.append(sorted(available, key=lambda t: (-len(words(t) & terms), t not in sources, t))[:3])
    proposals = {}
    for assignment in itertools.islice(itertools.product(*owners), 16):
        projected = list(dict.fromkeys(t for t in assignment if t))
        projs = [_header_expression(h, {t: graph.columns[t]} if t else {}) for h, t in zip(labels, assignment)]
        if any(e is None for e in projs):
            continue
        for filters in itertools.product(*possibilities):
            disjunction = bool(re.search(r"\bor\b", question, re.I))
            equality_keys = [(t, c) for _, t, c, pred in filters if isinstance(pred, exp.EQ)]
            if not disjunction and len(set(equality_keys)) != len(equality_keys):
                continue
            needed = list(dict.fromkeys(projected + [t for _, t, _, _ in filters]))
            # For COUNT(*) distinguish the counted entity from the table of
            # its filter. Include a question-supported entity as a candidate.
            bases = [needed]
            if not projected:
                bases.extend([t, *needed] for t in graph.columns if t not in needed
                             and words(t) and words(t) <= terms)
            for tables in bases:
                query = graph.joined(tables)
                if query is None:
                    continue
                query.set("expressions", [p.copy() for p in projs])
                if _UNIQUE.search(question) and not any(p.find(exp.AggFunc) for p in projs):
                    query = query.distinct()
                combine = exp.or_ if disjunction else exp.and_
                query = query.where(combine(*(p.copy() for _, _, _, p in filters)))
                score = (sum(s for s, _, _, _ in filters)
                         + sum(2 * len(words(t) & terms) + (t in sources) for t in set(tables))
                         - 3 * len(query.args.get("joins", ())))
                sql = query.sql(dialect="sqlite")
                if len(sql.encode("utf8")) <= MAX_SQL_BYTES:
                    proposals[sql] = max(proposals.get(sql, -100), score)
    return sorted(proposals, key=lambda s: (-proposals[s], s))
