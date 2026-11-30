"""Repair outer projections while preserving nested predicates and joins."""
from sqlglot import exp
from sql_repair_v5 import _projection_name
from sql_repair_v7 import _read_tree
from submission_v10 import RelationAgent


class ProjectionAgent(RelationAgent):
    def act(self, obs):
        history = obs["history"]
        labels = [c.lower().replace(" ", "") for c in obs["example"]["columns"]]
        for event in history:
            if event["tool"] != "check":
                continue
            if event["observation"].get("matches_example"):
                break
        else:
            for event in reversed(history):
                if event["tool"] != "check" or not event["observation"].get("ok"):
                    continue
                tree = _read_tree(event["sql"])
                if not isinstance(tree, exp.Select):
                    continue
                names = [_projection_name(n) for n in tree.selects]
                if names == labels or not all(names.count(k) == 1 for k in labels):
                    continue
                if any(node.is_int for clause in ("order", "group") if tree.args.get(clause)
                       for node in tree.args[clause].find_all(exp.Literal)):
                    continue
                tree.set("expressions", [tree.selects[names.index(k)].copy() for k in labels])
                sql = tree.sql(dialect="sqlite")
                if obs["remaining"] and len(sql.encode()) <= 16000 and not any(
                        e["tool"] == "check" and e["sql"] == sql for e in history):
                    self.proposal = sql
                    return {"tool": "check", "sql": sql}
        if history and history[-1]["tool"] == "check" and history[-1]["sql"] == getattr(self, "proposal", None) and history[-1]["observation"].get("matches_example"):
            return {"tool": "submit", "sql": self.proposal}
        return super().act(obs)


def create_agent(checkpoint=None):
    return ProjectionAgent()
