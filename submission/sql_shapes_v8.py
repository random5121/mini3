"""Predict coarse SQL properties from the question, public headers and draft."""

import re

from sqlglot import exp
from sql_repair_v7 import _read_tree, synthesis, words
from sql_repair_v6 import fk_candidates
from sql_repair_v8 import _canonical, hypotheses
from submission_v7 import SchemaRepairAgent


def shape(tree):
    if tree is None:
        return set()
    types = [type(n) for n in tree.walk()]
    flags = set()
    for name, cls in (("group", exp.Group), ("where", exp.Where), ("having", exp.Having),
                      ("order", exp.Order), ("limit", exp.Limit), ("join", exp.Join),
                      ("except", exp.Except), ("intersect", exp.Intersect), ("union", exp.Union),
                      ("or", exp.Or), ("not", exp.Not), ("like", exp.Like)):
        if cls in types:
            flags.add(name)
    if types.count(exp.Join) >= 2:
        flags.add("multiple_joins")
    if types.count(exp.Select) > 1:
        flags.add("multiple_scopes")
    if isinstance(tree, exp.Select) and tree.args.get("distinct"):
        flags.add("outer_distinct")
    if any(isinstance(n.this, exp.Distinct) for n in tree.find_all(exp.Count)):
        flags.add("distinct_count")
    if any(n.find(exp.Count) for n in tree.find_all(exp.Order)):
        flags.add("order_by_count")
    return flags


def inputs(question, headers, ordered, draft):
    tokens = re.findall(r"[a-z]+|\d+", question.lower())
    tokens = ["#" if t.isdigit() else t for t in tokens]
    result = {"word/" + t for t in tokens} | {"pair/" + a + "_" + b for a,b in zip(tokens,tokens[1:])}
    header_types = [re.match(r"^\s*(count|sum|avg|min|max)\s*\(", h, re.I) for h in headers]
    result.update("header/" + (m[1].lower() if m else "column") for m in header_types)
    if any("distinct" in h.lower() for h in headers):
        result.add("header/distinct")
    result.add("width/" + str(min(4, len(headers))))
    if ordered:
        result.add("ordered")
    result.update("draft/" + s for s in shape(_read_tree(draft)))
    return result


def logits(model, observation):
    values = inputs(observation["task"]["question"], observation["example"]["columns"],
                    observation["ordered"], observation["issue_sql"])
    return {name: max(-3.5, min(3.5, bias + sum(weights.get(k, 0) for k in sorted(values))))
            for name, (bias, weights) in model.items()}


class ShapeAgent(SchemaRepairAgent):
    def __init__(self, model, margin=1.5, search=True, rerank=True):
        super().__init__()
        self.model = model
        self.margin = margin
        self.shape_search = search
        self.shape_rerank = rerank
        self.prior = None
        self.scores = {}
        self.base_sql = None
        self.shape_trials = None

    def score(self, sql, observation):
        if sql not in self.scores:
            if self.prior is None:
                self.prior = logits(self.model, observation)
            tree = _read_tree(sql)
            if tree is None:
                return -1000
            score = sum(self.prior.get(k, 0) for k in sorted(shape(tree)))
            q = observation["task"]["question"]
            terms = words(q)
            used = set().union(*(words(n.name) for n in tree.find_all(exp.Table, exp.Column)))
            literals = {n.this for n in tree.find_all(exp.Literal) if n.is_string and n.this}
            grounded = sum(bool(re.search(r"(?<!\w)" + re.escape(v) + r"(?!\w)", q, re.I)) for v in literals)
            self.scores[sql] = score + .55 * len(used & terms) + .8 * grounded
        return self.scores[sql]

    def early_options(self, observation, graph):
        if not self.shape_search:
            return super().early_options(observation, graph)
        rebuilt = synthesis(observation, graph, self.protected)
        paths = fk_candidates(observation, graph)
        checked = [e["sql"] for e in observation["history"] if e["tool"] == "check"]
        seen = {_canonical(sql) for sql in checked}
        variants = []
        # Keep the strongest V7 reconstruction first. Use the learned shape
        # prior to allocate the remaining checks across different plans.
        for sql in list(rebuilt[:1]) + sorted(dict.fromkeys(paths + rebuilt),
                                               key=lambda s: -self.score(s, observation)):
            key = _canonical(sql)
            if key not in seen:
                seen.add(key)
                variants.append(sql)
            if len(variants) >= 3:
                break
        return variants

    def act(self, observation):
        if self.base_sql is None:
            action = super().act(observation)
            if action["tool"] != "submit" or not self.shape_rerank:
                return action
            self.base_sql = action["sql"]
        history = observation["history"]
        checked = {e["sql"]: e["observation"] for e in history if e["tool"] == "check"}
        passing = [s for s, f in checked.items() if f.get("matches_example")]
        if self.shape_trials is None:
            schema = next((e["observation"] for e in history if e["tool"] == "schema"), [])
            self.shape_trials = hypotheses(self.base_sql, observation, schema)[:3]
        options = [s for s in self.shape_trials if s not in checked and observation["remaining"]]
        if not passing and not options:
            return {"tool": "submit", "sql": self.base_sql}
        if self.base_sql in passing:
            passing.remove(self.base_sql)
            passing.insert(0, self.base_sql)
        def objective(s):
            return self.score(s, observation) + (self.margin if s == self.base_sql and s in passing else 0)
        selected = max(passing + options, key=objective)
        return {"tool": "submit" if selected in passing else "check", "sql": selected}
