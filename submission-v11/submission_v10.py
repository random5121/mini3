"""Relation-aware SQL generation for grouped counts and negative existence."""

import re
from functools import lru_cache
import json
from pathlib import Path

from sqlglot import exp
from sql_patterns_v9 import _NUMBERS
from sql_repair_v2.common import MAX_SQL_BYTES
from sql_repair_v3.rules import _header_expression
from sql_repair_v5 import _bounds
from sql_repair_v5 import _projection_name
from sql_repair_v6 import Relations, _column
from sql_repair_v7 import _grouping, _predicates, _read_tree, words
from sql_repair_v8 import _canonical
from submission_v9 import GroundedAgent
from sql_filters_v10 import filter_candidates, _COMPLEX
from sql_comparison_v10 import comparison_candidates, comparison_cue
from sql_repair_v2.agent import hint_candidates


_ABSENT = re.compile(r"\b(without|never|no|none|not (?:have|had|in|used|any|been)|"
                     r"(?:don't|doesn't|didn't|do not|does not|did not) (?:have|advise|participate|appear))\b")
_FREQUENCY = re.compile(r"\b(most|fewest|least)\b.{0,28}\b(times|often|frequently)\b|"
                        r"\b(?:most|fewest)\s+(?!recent|expensive|popular)\w+s\b")
_ROLE_WORDS = ({"start", "source", "origin", "src", "departure", "depart"},
               {"end", "destination", "dst", "arrival", "arrive"},
               {"win", "won", "winning", "winner"}, {"lose", "lost", "losing", "loser"})


def terms(text):
    result = words(text)
    for group in _ROLE_WORDS:
        if result & group:
            result = result | group
    return result


def intent(obs):
    q = obs["task"]["question"].lower()
    absent = _ABSENT.search(q)
    if absent:
        return "absence", absent.end()
    frequency = _grouping(q)
    if not frequency and (match := _FREQUENCY.search(q)):
        frequency = "low" if re.search("fewest|least", match[0]) else "high"
    if frequency or any("count(" in h.lower() for h in obs["example"]["columns"]) or (
            re.search(r"more than|fewer than|at least|at most", q)
            and re.search(r"\b(each|times|have|has|reported|who)\b", q)):
        return "count", frequency
    return None, None


def relation_candidates(obs, schema, family, cue, sources):
    q = obs["task"]["question"].lower()
    labels = obs["example"]["columns"]
    graph = Relations(schema)
    trees = [tree for s in sources if (tree := _read_tree(s)) is not None]
    refs = {t.name.lower() for tree in trees for t in tree.find_all(exp.Table)}
    vocab = terms(q)
    inner_vocab = terms(q[cue:]) if family == "absence" else vocab
    outer_vocab = terms(q[:cue]) if family == "absence" else vocab
    numeric = re.sub(r"\b(" + "|".join(_NUMBERS) + r")\b", lambda m: str(_NUMBERS[m[0]]), q)
    bounds = _bounds(numeric)
    has_count = any(h.lower().startswith("count(") for h in labels)
    if family == "count" and not (cue or has_count or bounds):
        return []
    preds = [p for tree in trees for p in _predicates(tree, graph, q)]
    has_literal = any(p.is_string and p.this.strip("% ").lower() in q
                      for tree in trees for p in tree.find_all(exp.Literal))
    ranked = {}
    foreign_keys = {(t["name"].lower(), (fk["from"] or "").lower(), fk["table"].lower(),
                     (fk["to"] or "").lower()) for t in schema for fk in t.get("foreign_keys", [])}
    for outer, columns in graph.columns.items():
        projs = [_header_expression(h, {outer: columns}) for h in labels]
        if not projs or any(p is None for p in projs):
            continue
        keys = [p for p in projs if isinstance(p, exp.Column)]
        if family == "count" and not keys:
            continue
        outer_terms = terms(outer)
        # Consider parallel FKs independently. For example, a trip's start
        # and end both point to the same location table.
        for target, left, right, inferred in sorted(graph.edges[outer]):
            if family == "count" and (target, right, outer, left) not in foreign_keys:
                continue
            inner_terms = terms(target) - outer_terms
            role = terms(right) - outer_terms - {"code", "key", "number"}
            inner_support = len(inner_terms & inner_vocab)
            role_support = len(role & inner_vocab)
            if not (inner_support or role_support or target in refs):
                continue
            if family == "count" and (not (inner_support or role_support)
                                       and not (cue and target in refs)):
                continue
            score = (4 * len(outer_vocab & outer_terms) + 4 * inner_support
                     + 2 * role_support + (target in refs) + (outer in refs) - 3 * inferred)
            selected = graph.joined([outer])
            selected.set("expressions", projs)
            table = exp.Table(this=exp.to_identifier(target, quoted=True))
            key, fk = _column(outer, left), _column(target, right)
            conditions = {p.sql(): p for owner, p in preds if owner == target}
            if family == "absence":
                if has_literal and not conditions:
                    continue
                inside = exp.select("1").from_(table).where(fk.eq(key))
                if conditions:
                    inside = inside.where(exp.and_(*conditions.values()))
                selected = selected.where(exp.not_(exp.Exists(this=inside)))
            else:
                applicable = {p.sql(): p for owner, p in preds if owner in (outer, target)}
                group_bound = len(bounds) == 1 and (any(t.find(exp.Having) for t in trees)
                    or re.search(r"\b(times|at least|more than|fewer than)\b", q))
                if has_literal and not applicable:
                    continue
                selected = selected.join(table, on=key.eq(fk))
                filters = [p for p in applicable.values() if not
                           (group_bound and p.expression.is_number and p.expression.this in bounds)]
                if filters:
                    selected = selected.where(exp.and_(*filters))
                selected = selected.group_by(fk.copy())
                count = exp.Count(this=exp.Star())
                if group_bound:
                    value, op = next(iter(bounds.items()))
                    selected = selected.having(op(this=count.copy(), expression=exp.Literal.number(value)))
                if cue:
                    limit = re.search(r"\btop\s+(\d+)", numeric)
                    selected = selected.order_by(exp.Ordered(this=count, desc=cue == "high",
                        nulls_first=cue == "low")).limit(int(limit[1]) if limit else 1)
                elif obs["ordered"]:
                    continue
            sql = selected.sql(dialect="sqlite")
            if len(sql.encode("utf8")) <= MAX_SQL_BYTES:
                ranked[sql] = max(score, ranked.get(sql, -100))
    return sorted(ranked, key=lambda s: (-ranked[s], s))


class RelationAgent:
    def __init__(self, count=True, absence=True, filters=True, comparison=True):
        self.base = GroundedAgent()
        self.enabled = {"count": count, "absence": absence, "filter": filters}
        self.queue = None
        self.fallback = None
        self.comparison = comparison
        self.threshold_sql = None

    def compare(self, obs, cue):
        history = obs["history"]
        checks = {e["sql"]: e["observation"] for e in history if e["tool"] == "check"}
        if self.threshold_sql is not None:
            if checks.get(self.threshold_sql, {}).get("matches_example"):
                return {"tool": "submit", "sql": self.threshold_sql}
            self.comparison = False
            return None
        hints = hint_candidates(history)
        if hints is None or not set(hints) <= checks.keys() or not obs["remaining"]:
            return None
        if any(f.get("matches_example") for f in checks.values()):
            self.comparison = False
            return None
        schema = next((e["observation"] for e in history if e["tool"] == "schema"), None)
        if schema is None:
            return {"tool": "schema"} if obs["remaining"] >= 2 else None
        trees = [t for s in checks if (t := _read_tree(s)) is not None]
        seen = {_canonical(s) for s in checks}
        for sql in comparison_candidates(obs, schema, trees, cue):
            if _canonical(sql) not in seen:
                self.threshold_sql = sql
                return {"tool": "check", "sql": sql}
        self.comparison = False
        return None

    def act(self, obs):
        if self.comparison and (cue := comparison_cue(obs["task"]["question"])):
            action = self.compare(obs, cue)
            if action is not None:
                return action
        if self.fallback is None:
            action = self.base.act(obs)
            if action["tool"] != "submit":
                return action
            self.fallback = action
        if self.queue is None and not obs["remaining"]:
            return self.fallback
        family, cue = intent(obs)
        q = obs["task"]["question"]
        if (not obs["ordered"] and not _COMPLEX.search(q)
                and re.search(r"""\d|["']""", q + obs["issue_sql"]) and family != "absence"):
            family = "filter"
        if not self.enabled.get(family):
            return self.fallback
        history = obs["history"]
        checks = {e["sql"]: e["observation"] for e in history if e["tool"] == "check"}
        schema = next((e["observation"] for e in history if e["tool"] == "schema"), None)
        passed = [s for s, fb in checks.items() if fb.get("matches_example")]
        # Keep the base solution for the common case where the example is
        # informative and an original candidate already satisfies it.
        if self.queue is None and passed and obs["example"]["row_count"] > 1:
            return self.fallback
        if schema is None and obs["remaining"] >= 2:
            return {"tool": "schema"}
        if self.queue is None:
            hints = next((e["observation"] for e in history if e["tool"] == "repair_hint"), [])
            sources = list(dict.fromkeys([obs["issue_sql"], *[s for s in hints if s in checks]]))
            if family == "filter" and schema:
                trees = [tree for s in sources if (tree := _read_tree(s)) is not None]
                self.queue = filter_candidates(obs, schema, trees)[:2]
            else:
                self.queue = relation_candidates(obs, schema, family, cue, sources)[:2] if schema else []
            if checks.get(self.fallback["sql"], {}).get("matches_example"):
                self.queue = [s for s in self.queue if justifies_change(
                    self.fallback["sql"], s, obs, family)]
        prior = {_canonical(s): (s, fb) for s, fb in checks.items()}
        for sql in self.queue:
            key = _canonical(sql)
            if key in prior:
                checked_sql, feedback = prior[key]
                if feedback.get("matches_example"):
                    return {"tool": "submit", "sql": checked_sql}
            elif obs["remaining"]:
                return {"tool": "check", "sql": sql}
        return self.fallback


def justifies_change(current, candidate, obs, family):
    before, after = _read_tree(current), _read_tree(candidate)
    if not isinstance(before, exp.Select) or not isinstance(after, exp.Select):
        return False
    q = obs["task"]["question"].casefold()
    # A simpler query can pass a nearly empty public database after dropping
    # an essential condition. Preserve question-supported numbers and names.
    def values(tree):
        return {v.this.casefold() for v in tree.find_all(exp.Literal)
                if v.this and v.this.casefold() in q and v.find_ancestor(exp.Limit) is None}
    new_values = " ".join(sorted(values(after)))
    if any(v not in new_values and not all(w in new_values for w in v.split())
           for v in values(before)):
        return False
    if family == "absence":
        return not any(before.find(kind) for kind in (exp.Except, exp.Not, exp.Exists))
    if family == "count":
        return not before.find(exp.Join) and bool(before.find(exp.Group))
    if before.find(exp.Having) or before.find(exp.Group) or before.find(exp.Subquery):
        return False
    labels = [s.casefold().replace(" ", "") for s in obs["example"]["columns"]]
    if [_projection_name(n) for n in before.selects] != labels:
        return True
    old_tables = {t.name.lower() for t in before.find_all(exp.Table)}
    new_tables = {t.name.lower() for t in after.find_all(exp.Table)}
    lost = set().union(*(words(t) for t in old_tables - new_tables))
    kept = set().union(*(words(t) for t in new_tables))
    if (lost - kept) & words(q):
        return False
    return (len(new_tables) < len(old_tables)
            or len(values(after)) > len(values(before)))


@lru_cache(maxsize=4)
def _options(path):
    opts = json.loads(Path(path).read_text(encoding="utf8"))
    if not isinstance(opts, dict) or any(k not in {"count", "absence", "filters", "comparison"} or type(v) is not bool
                                         for k, v in opts.items()):
        raise ValueError("Expected boolean count and absence switches")
    return opts


def create_agent(checkpoint=None):
    return RelationAgent(**(_options(checkpoint) if checkpoint else {}))
