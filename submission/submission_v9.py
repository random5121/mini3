"""Feedback-driven structural repair with optional public value grounding."""

from functools import lru_cache
import json
from pathlib import Path
import re

from sqlglot import exp
from sql_grounding_v9 import links, probe
from sql_patterns_v9 import pattern_cues, patterns
from sql_repair_v2.agent import hint_candidates
from sql_repair_v2.common import MAX_SQL_BYTES
from sql_repair_v6 import Relations
from sql_repair_v7 import _read_tree
from sql_repair_v8 import _canonical
from sql_semantics_v9 import builds, edits, foreign_key_edit
from submission_v7 import SchemaRepairAgent


def _terms_for_probe(q, trees):
    return (any(n.is_string for t in trees for n in t.find_all(exp.Literal))
            or bool(re.search(r"""["']\w|\b(?:named|called|located|from|either|both)\b""", q, re.I)))


def _value_edits(tree, linked):
    """Accept stored spellings only if the specified column supports them."""
    fixed = tree.copy()
    changed = False
    for op in fixed.walk():
        if not isinstance(op, (exp.EQ, exp.NEQ)):
            continue
        c, v = op.this, op.expression
        if not isinstance(c, exp.Column) or not isinstance(v, exp.Literal) or not v.is_string:
            continue
        scope = op.find_ancestor(exp.Select)
        if scope is None or not scope.args.get("from"):
            continue
        tables = [scope.args["from"].this] + [j.this for j in scope.args.get("joins", ())]
        owners = [t.name.lower() for t in tables if isinstance(t, exp.Table)
                  and (not c.table or t.alias_or_name.lower() == c.table.lower())]
        if len(owners) != 1:
            continue
        options = {s for t, col, s in linked.get(v.this.strip().casefold(), ())
                   if col == c.name.lower() and t == owners[0]}
        if len(options) == 1 and v.this not in options:
            v.set("this", next(iter(options)))
            changed = True
    return fixed.sql(dialect="sqlite") if changed else None


class GroundedAgent:
    def __init__(self, structural=True, grounding=True, relational=True, keys=False):
        self.base = SchemaRepairAgent()
        self.structural = structural
        self.grounding = grounding
        self.relational = relational
        self.keys = keys
        self.incumbent = None
        self.lookup = None
        self.early_done = False
        self.early_active = False
        self.queue = None

    def act(self, obs):
        history = obs["history"]
        checks = {e["sql"]: e["observation"] for e in history if e["tool"] == "check"}
        schema = next((e["observation"] for e in history if e["tool"] == "schema"), None)
        remaining = obs["remaining"]
        hints = hint_candidates(history)
        if hints is None or not set(hints) <= checks.keys():
            return self.base.act(obs)
        passed = [sql for sql, fb in checks.items() if fb.get("matches_example")]
        q = obs["task"]["question"].lower()
        if self.incumbent is None and not self.early_active:
            # Preserve v7's first schema-based proposal for numeric filters
            # and grouped thresholds, which have little need of a text lookup.
            threshold = re.search(r"\b(between|at least|at most|more than|less than|over|under)\b", q)
            text_cue = any("'" in s for s in hints) or "'" in obs["issue_sql"]
            self.early_active = bool(self.grounding and not passed and schema
                                     and not self.early_done and remaining
                                     and (text_cue or not threshold))
            if not self.early_active:
                action = self.base.act(obs)
                if action["tool"] != "submit":
                    return action
                self.incumbent = action["sql"]
        early = self.early_active
        fallback = {"tool": "submit", "sql": self.incumbent or obs["issue_sql"]}
        if not remaining and not self.queue:
            return self.base.act(obs) if early else fallback
        if self.queue is None:
            sources = list(dict.fromkeys([self.incumbent or obs["issue_sql"], *hints, obs["issue_sql"]]))
            parsed = [_read_tree(s) for s in sources]
            trees = [t for t in parsed if isinstance(t, (exp.Select, exp.SetOperation))]
            selected = parsed[0] if isinstance(parsed[0], (exp.Select, exp.SetOperation)) else None
            eligible = self.grounding and _terms_for_probe(q, trees)
            public = obs["example"]
            weak = not passed or public["row_count"] == 0 or public["rows"] in ([[None]], [[0]])
            inspect_values = eligible and weak
            inspect_structure = self.structural and selected is not None and (
                selected.find(exp.Join) or selected.find(exp.Distinct) or selected.find(exp.AggFunc)
                or [c.lower() for c in public["columns"]] != [x.output_name.lower() for x in selected.selects])
            use_patterns = self.relational and pattern_cues(q) and selected is not None and (
                not passed or obs["ordered"] or selected.find(exp.Group) or selected.find(exp.Subquery))
            inspect_keys = self.keys and selected is not None and selected.find(exp.Join)
            if schema is None and remaining >= 2 and (inspect_structure or use_patterns or inspect_keys
                                                      or (inspect_values and remaining >= 3)):
                return {"tool": "schema"}
            linked = {}
            complete_lookup = False
            if inspect_values and schema:
                if self.lookup is None and remaining >= 2:
                    self.lookup = probe(obs, schema, trees)
                if self.lookup:
                    event = next((e for e in history if e["tool"] == "execute" and e["sql"] == self.lookup[0]), None)
                    if event is None:
                        return {"tool": "execute", "sql": self.lookup[0]}
                    linked = links(event["observation"], self.lookup[1])
                    complete_lookup = not event["observation"].get("truncated", False)
            options = []
            if linked and selected is not None and complete_lookup:
                options.append(_value_edits(selected, linked))
            graph = Relations(schema) if schema else None
            if graph and inspect_keys:
                options.append(foreign_key_edit(sources[0], graph, q))
            if use_patterns and graph:
                options.extend(patterns(obs, graph, trees, selected))
            if not early and self.structural and self.incumbent:
                options.extend(edits(self.incumbent, obs, schema or []))
            if schema and self.grounding and (linked or not passed):
                # A public match may be displaced by rebuilt SQL only if an
                # observed question value lacks supporting predicate evidence.
                used = {(p.this.name.lower(), p.expression.this.strip().lower())
                        for p in selected.walk() if isinstance(p, (exp.EQ, exp.NEQ))
                        and isinstance(p.this, exp.Column) and isinstance(p.expression, exp.Literal)
                        and p.expression.is_string} if selected is not None else set()
                missing = any(len(records) == 1 and (records[0][1], v) not in used
                              and not any(old == v and col.lower() in q for col, old in used)
                              for v, records in linked.items())
                if not passed or (missing and complete_lookup):
                    options.extend(builds(obs, graph, trees, linked))
            self.queue = []
            seen = set()
            for s in filter(None, options):
                if len(s.encode("utf8")) <= MAX_SQL_BYTES and (key := _canonical(s)) not in seen:
                    self.queue.append(s)
                    seen.add(key)
                    if len(self.queue) >= (2 if early else 4):
                        break
        prior = {_canonical(s): (s, fb) for s, fb in checks.items()}
        for s in self.queue:
            checked = prior.get(_canonical(s))
            if checked:
                if checked[1].get("matches_example"):
                    return {"tool": "submit", "sql": checked[0]}
            elif remaining:
                return {"tool": "check", "sql": s}
        if early:
            self.early_done, self.early_active, self.queue = True, False, None
            return self.base.act(obs)
        return fallback


@lru_cache(maxsize=4)
def _options(path):
    opts = json.loads(Path(path).read_text(encoding="utf8"))
    if (not isinstance(opts, dict) or set(opts) - {"grounding", "structural", "relational", "keys"}
            or any(type(v) is not bool for v in opts.values())):
        raise ValueError("Expected boolean structural, grounding, relational and keys switches")
    return opts


def create_agent(checkpoint=None):
    return GroundedAgent(**(_options(checkpoint) if checkpoint else {}))
