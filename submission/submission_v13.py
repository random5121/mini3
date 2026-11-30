"""Test smaller queries when the draft repeats schema words as data filters."""
from sqlglot import exp
from sql_repair_v2.common import MAX_SQL_BYTES, parse_select
from sql_repair_v4 import _conditions
from sql_repair_v7 import words
from sql_repair_v8 import _canonical, _drop_leaf
from submission_v11 import ProjectionAgent


def simpler_queries(sql, question, schema):
    tree = parse_select(sql)
    if tree is None or not tree.args.get("from"):
        return
    terms = words(question)
    relations = set().union(*(words(t.name) for t in tree.find_all(exp.Table)))
    predicates = list(_conditions(tree).values())
    for i, pred in enumerate(predicates):
        if not isinstance(pred, exp.EQ) or not isinstance(pred.this, exp.Column):
            continue
        value = pred.expression
        if not isinstance(value, exp.Literal) or not value.is_string:
            continue
        literal = words(value.this)
        if not literal or not literal <= relations or any(c in question for c in
                ("'" + value.this + "'", '"' + value.this + '"')):
            continue
        fixed = tree.copy()
        fixed.set("where", None)
        rest = [p.copy() for j, p in enumerate(predicates) if i != j]
        if rest:
            fixed = fixed.where(exp.and_(*rest))
        yield fixed
    # Strip multiple unreferenced joins that can independently alter row counts.
    frontier = [tree]
    for depth in range(3):
        following = {}
        for parent in frontier:
            for smaller in _drop_leaf(parent, schema):
                old = {t.name for t in parent.find_all(exp.Table)}
                new = {t.name for t in smaller.find_all(exp.Table)}
                lost = set().union(*(words(t) for t in old - new))
                retained = set().union(*(words(t) for t in new))
                if (lost - retained) & terms:
                    continue
                following[smaller.sql()] = smaller
        frontier = list(following.values())[:8]
        if depth:
            yield from frontier


class SimplifyAgent(ProjectionAgent):
    def __init__(self):
        super().__init__()
        self.fallback = None
        self.queue = None

    def act(self, obs):
        history = obs["history"]
        if history and history[-1].get("sql") == getattr(self, "early_sql", "") and history[-1].get("observation", {}).get("matches_example"):
            return {"tool": "submit", "sql": self.early_sql}
        if obs["remaining"] and not hasattr(self, "early_sql") and any(e["tool"] == "repair_hint" for e in history):
            checked = {e["sql"]: e["observation"] for e in history if e["tool"] == "check"}
            if not any(f.get("matches_example") for f in checked.values()):
                for source in checked:
                    for tree in simpler_queries(source, obs["task"]["question"], []):
                        candidate = tree.sql(dialect="sqlite")
                        if candidate not in checked and len(candidate.encode()) <= MAX_SQL_BYTES:
                            self.early_sql = candidate
                            return {"tool": "check", "sql": candidate}
        if self.fallback is None:
            action = super().act(obs)
            if action["tool"] != "submit":
                return action
            self.fallback = action
        history = obs["history"]
        checks = {e["sql"]: e["observation"] for e in history if e["tool"] == "check"}
        if self.queue is None:
            if not obs["remaining"]:
                return self.fallback
            schema = next((e["observation"] for e in history if e["tool"] == "schema"), [])
            sql = self.fallback["sql"]
            sources = [sql] if checks.get(sql, {}).get("matches_example") else [sql, *checks]
            self.queue = []
            seen = {_canonical(s) for s in checks}
            for s in dict.fromkeys(sources):
                for tree in simpler_queries(s, obs["task"]["question"], schema):
                    proposal = tree.sql(dialect="sqlite")
                    key = _canonical(proposal)
                    if key not in seen and len(proposal.encode()) <= MAX_SQL_BYTES:
                        seen.add(key)
                        self.queue.append(proposal)
        for sql in self.queue[:2]:
            if checks.get(sql, {}).get("matches_example"):
                return {"tool": "submit", "sql": sql}
            if sql not in checks and obs["remaining"]:
                return {"tool": "check", "sql": sql}
        return self.fallback


def create_agent(checkpoint=None):
    return SimplifyAgent()
