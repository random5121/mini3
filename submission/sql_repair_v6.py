"""Bounded join reconstruction using the schema returned by the official tool."""

from collections import defaultdict

from sqlglot import exp
from sql_repair_v2.common import make_candidate, parse_select, sql_key
from sql_repair_v2.schema_rules import _affinity
from sql_repair_v3.rules import _rebuild_projection


def _column(table, name):
    return exp.column(name, table=table, quoted=True)


def _key_type(declaration):
    kind = _affinity(declaration)
    if kind == "other" and declaration.upper().startswith(("DECIMAL", "NUMERIC", "NUMBER")):
        return "numeric"
    return kind


class Relations:
    def __init__(self, schema):
        self.columns = {t["name"].lower(): {c["name"].lower() for c in t["columns"]} for t in schema}
        self.edges = defaultdict(set)
        self._paths = {}
        declared = set()
        for table in schema:
            left = table["name"].lower()
            for fk in table.get("foreign_keys", []):
                right = fk["table"].lower()
                a, b = (fk["from"] or "").lower(), (fk["to"] or "").lower()
                if a in self.columns[left] and b in self.columns.get(right, ()):
                    self._edge(left, a, right, b, 0)
                    declared.add(frozenset((left, right)))
        for table in schema:
            pk = [c for c in table["columns"] if c.get("pk")]
            if len(pk) != 1:
                continue
            owner, key = table["name"].lower(), pk[0]["name"].lower()
            if key in {"id", "name", "code", "type", "number", "date", "year"} or len(key) < 4:
                continue
            for other in schema:
                child = other["name"].lower()
                if child == owner or frozenset((child, owner)) in declared:
                    continue
                if any(c["name"].lower() == key and not c.get("pk")
                       and _key_type(c["type"]) == _key_type(pk[0]["type"]) != "other"
                       for c in other["columns"]):
                    self._edge(owner, key, child, key, 1)

    def _edge(self, a, col_a, b, col_b, inferred):
        if a != b:
            self.edges[a].add((b, col_a, col_b, inferred))
            self.edges[b].add((a, col_b, col_a, inferred))

    def path(self, start, end):
        key = (start, end)
        if key not in self._paths:
            paths = []

            def visit(table, seen, edges, inferred):
                if table == end:
                    paths.append(((inferred, len(edges)), edges))
                elif len(edges) < 4:
                    for target, left, right, cost in self.edges[table]:
                        if target not in seen and inferred + cost <= 1:
                            visit(target, seen | {target}, edges + [(table, left, target, right)],
                                  inferred + cost)

            visit(start, {start}, [], 0)
            paths.sort(key=lambda item: item[0])
            self._paths[key] = (paths[0][1] if paths and
                                (len(paths) == 1 or paths[0][0] != paths[1][0]) else None)
        return self._paths[key]

    def joined(self, tables):
        if not tables:
            return None
        first = tables[0]
        query = exp.select().from_(exp.Table(this=exp.to_identifier(first, quoted=True)))
        attached = {first}
        for target in tables[1:]:
            if target in attached:
                continue
            paths = [path for src in sorted(attached) if (path := self.path(src, target))
                     and all(b not in attached for _, _, b, _ in path)]
            if not paths:
                return None
            paths.sort(key=len)
            if len(paths) > 1 and len(paths[0]) == len(paths[1]):
                return None
            for a, col_a, b, col_b in paths[0]:
                query = query.join(exp.Table(this=exp.to_identifier(b, quoted=True)),
                                   on=_column(a, col_a).eq(_column(b, col_b)))
                attached.add(b)
        return query


def joined_candidates(sql, headers, graph):
    tree = parse_select(sql)
    if tree is None or not tree.args.get("from"):
        return []
    joins = tree.args.get("joins", [])
    if any(j.side or not isinstance(j.args.get("on"), exp.EQ)
           or not all(isinstance(x, exp.Column) for x in (j.args["on"].this, j.args["on"].expression))
           for j in joins):
        return []
    tables = [tree.args["from"].this] + [j.this for j in joins]
    if any(not isinstance(t, exp.Table) or t.name.lower() not in graph.columns for t in tables):
        return []
    names = [t.name.lower() for t in tables]
    if len(set(names)) != len(names):
        return []
    aliases = {t.alias_or_name.lower(): t.name.lower() for t in tables}
    for h in headers:
        owners = [name for name, cols in graph.columns.items() if h.lower() in cols]
        if len(owners) == 1 and owners[0] not in names:
            names.append(owners[0])
    if len(names) < 2:
        return []
    joined = graph.joined(names)
    if joined is None:
        return []
    fixed = tree.copy()
    fixed.set("from", joined.args["from"])
    fixed.set("joins", joined.args.get("joins", []))
    for k, value in fixed.args.items():
        if k in {"from", "joins"}:
            continue
        for item in value if isinstance(value, list) else [value]:
            if isinstance(item, exp.Expression):
                for col in item.find_all(exp.Column):
                    if col.table.lower() in aliases:
                        col.set("table", exp.to_identifier(aliases[col.table.lower()], quoted=True))
                    elif not col.table:
                        owners = [n for n in names if col.name.lower() in graph.columns[n]]
                        if len(owners) == 1:
                            col.set("table", exp.to_identifier(owners[0], quoted=True))
    bindings = {n: graph.columns[n] for n in names}
    projected = _rebuild_projection(fixed, headers, bindings)
    return [q for q in (projected, fixed) if q is not None]


def fk_candidates(observation, graph):
    checked = [e["sql"] for e in observation["history"] if e["tool"] == "check"]
    seen = {sql_key(sql) for sql in checked}
    output = []
    for sql in checked:
        for tree in joined_candidates(sql, observation["example"]["columns"], graph):
            candidate = make_candidate(tree, "fk_path", "Connect relevant tables via schema keys", 0)
            if candidate and sql_key(candidate.sql) not in seen:
                seen.add(sql_key(candidate.sql))
                output.append(candidate.sql)
    return output
