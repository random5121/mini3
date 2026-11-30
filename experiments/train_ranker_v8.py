"""Fit a small pairwise ranker from official train rollouts and scorer labels."""

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import json
import math
from pathlib import Path

from mp3_sql.common import BUDGET, PROTOCOL, digest, load_bank, write_json
from mp3_sql.environment import Tools, rollout
from mp3_sql.score import load_cases, score_document
from submission_v8 import RankedAgent
from sql_repair_v8 import features


def collect(workers):
    rows, manifest, folder = load_bank("train")
    cache = {}
    environment = Tools(folder, manifest, cache=cache)
    cases, root = load_cases("train", folder)
    examples = [{"db": row["db_id"], "candidates": {}} for row in rows]
    index, rounds = 0, 1
    while index < rounds:
        def run(row):
            agent = RankedAgent({}, explore_index=index)
            pred = rollout(row, environment, agent)
            context = {"task": {"question": row["question"]}, "issue_sql": row["issue_sql"],
                       "ordered": row["ordered"], "example": row["example"]}
            return pred, len(agent.pool), features(pred["sql"], agent.baseline, context)

        with ThreadPoolExecutor(max_workers=workers) as pool:
            batch = list(pool.map(run, rows))
        doc = {"protocol": PROTOCOL, "budget": BUDGET, "bank_sha256": digest(folder / "train.jsonl"),
               "manifest_sha256": digest(folder / "manifest.json"), "predictions": [v[0] for v in batch]}
        # Only the official scorer receives references and grading database locations.
        score = score_document(doc, rows, manifest, folder, cases, root, workers=workers, cache=cache)
        for ex, (pred, count, feats), grade in zip(examples, batch, score["per_question"]):
            ex["candidates"][pred["sql"]] = [feats, int(grade["passed"])]
            rounds = max(rounds, count)
        index += 1
        print(f"Scored candidate position {index}/{rounds}", flush=True)
    return [{"db": ex["db"], "candidates": list(ex["candidates"].values())} for ex in examples]


def fit(examples):
    diffs = []
    n_groups = 0
    for ex in examples:
        good = [f for f, y in ex["candidates"] if y]
        bad = [f for f, y in ex["candidates"] if not y]
        if good and bad:
            n_groups += 1
        for a in good:
            for b in bad:
                diff = {k: a.get(k, 0) - b.get(k, 0) for k in a.keys() | b.keys()}
                diffs.append(({k: d for k, d in diff.items() if d}, 1 / (len(good) * len(bad))))
    weights = {}
    for _ in range(180):
        grad = Counter()
        for d, mass in diffs:
            z = sum(v * weights.get(k, 0) for k, v in d.items())
            step = mass / (1 + math.exp(max(-40, min(40, z))))
            for k, v in d.items():
                grad[k] += v * step
        for k in grad:
            w = weights.get(k, 0)
            weights[k] = w + .23 * (grad[k] / max(1, n_groups) - .035 * w)
    return weights


def choices(examples, weights):
    result = []
    for ex in examples:
        pool = ex["candidates"]
        scores = [sum(weights.get(k, 0) * v for k, v in f.items()) for f, _ in pool]
        best = max(range(len(pool)), key=scores.__getitem__)
        result.append((scores[best] - scores[0], pool[best][1], pool[0][1]))
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=2, choices=[1, 2, 4])
    parser.add_argument("--output-dir", type=Path, default=Path("outputs/v8/fit"))
    parser.add_argument("--model", type=Path, default=Path("submission/ranker-v8.json"))
    args = parser.parse_args()
    examples = collect(args.workers)
    groups = sorted({ex["db"] for ex in examples})
    heldout = []
    for fold in range(5):
        excluded = set(groups[fold::5])
        train = [ex for ex in examples if ex["db"] not in excluded]
        heldout.extend(choices([ex for ex in examples if ex["db"] in excluded], fit(train)))
    scores = []
    for margin in (0, .25, .5, 1, 2, 4):
        gains = sum(g and not b and d > margin for d, g, b in heldout)
        losses = sum(b and not g and d > margin for d, g, b in heldout)
        scores.append({"margin": margin, "gains": gains, "losses": losses})
    chosen = max(scores, key=lambda r: (r["gains"] - r["losses"], -r["losses"], r["margin"]))
    weights = fit(examples)
    write_json(args.model, {"margin": chosen["margin"], "weights": dict(sorted(weights.items()))})
    write_json(args.output_dir / "summary.json", {
        "split": "train", "databases": len(groups), "tasks": len(examples),
        "features": len(weights), "model_sha256": digest(args.model),
        "training_bank_sha256": digest(load_bank("train")[2] / "train.jsonl"),
        "pool_sizes": dict(Counter(len(ex["candidates"]) for ex in examples)),
        "mixed_label_tasks": sum(len({y for _, y in e["candidates"]}) > 1 for e in examples),
        "first_candidate_correct": sum(e["candidates"][0][1] for e in examples),
        "best_in_pool": sum(max(y for _, y in e["candidates"]) for e in examples),
        "five_fold_db_heldout": scores, "selected_margin": chosen["margin"]})
    print(json.dumps(scores), flush=True)


if __name__ == "__main__":
    main()
