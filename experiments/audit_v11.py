"""Audit v11's checked candidates through fresh training rollouts and scorer replay."""
from concurrent.futures import ThreadPoolExecutor
from mp3_sql.common import BUDGET, PROTOCOL, digest, load_bank, write_json
from mp3_sql.environment import Tools, rollout
from mp3_sql.score import load_cases, score_document
from submission_v11 import ProjectionAgent


class Choose:
    def __init__(self, position):
        self.base = ProjectionAgent()
        self.position = position
        self.pool = []

    def act(self, obs):
        action = self.base.act(obs)
        if action["tool"] == "submit":
            self.pool = list(dict.fromkeys([action["sql"], *(e["sql"] for e in obs["history"] if e["tool"] == "check")]))
            return {"tool": "submit", "sql": self.pool[min(self.position, len(self.pool)-1)]}
        return action


def main():
    rows, manifest, folder = load_bank("train")
    cache = {}
    tools = Tools(folder, manifest, cache=cache)
    cases, root = load_cases("train", folder)
    outcomes = [dict() for _ in rows]
    position, rounds = 0, 1
    while position < rounds:
        def run(row):
            agent = Choose(position)
            return rollout(row, tools, agent), agent
        with ThreadPoolExecutor(4) as pool:
            batch = list(pool.map(run, rows))
        doc = dict(protocol=PROTOCOL, budget=BUDGET, bank_sha256=digest(folder/"train.jsonl"),
                   manifest_sha256=digest(folder/"manifest.json"), predictions=[x for x,a in batch])
        scores = score_document(doc, rows, manifest, folder, cases, root, cache=cache)
        for result,(pred,agent),score in zip(outcomes,batch,scores["per_question"]):
            result[pred["sql"]] = score["passed"]
            rounds = max(rounds,len(agent.pool))
        position += 1
        print(position, rounds, flush=True)
    baseline = sum(next(iter(r.values())) for r in outcomes)
    covered = sum(any(r.values()) for r in outcomes)
    summary = dict(tasks=len(rows), candidates=sum(map(len,outcomes)), baseline=baseline,
                   covered=covered, selection_errors=covered-baseline, uncovered=len(rows)-covered)
    write_json("outputs/v14/train-coverage.json", summary)
    print(summary)


if __name__ == "__main__":
    main()
