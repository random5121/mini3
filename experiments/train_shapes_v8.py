"""Train regularized binary SQL-property classifiers on the official training split."""

import math
from collections import defaultdict
from pathlib import Path

from mp3_sql.common import load_bank, read_jsonl, write_json, digest
from sql_shapes_v8 import shape, inputs
from sql_repair_v7 import _read_tree


def main():
    rows, _, folder = load_bank("train")
    refs = {r["id"]: r["gold_sql"] for r in read_jsonl(folder / "train_memory.jsonl")}
    examples = []
    occurrence = defaultdict(set)
    for row in rows:
        f = inputs(row["question"], row["example"]["columns"], row["ordered"], row["issue_sql"])
        for k in f:
            occurrence[k].add(row["db_id"])
        examples.append((f, shape(_read_tree(refs[row["id"]]))))
    vocab = sorted(k for k, dbs in occurrence.items() if len(dbs) >= 3)
    indices = {k:i for i,k in enumerate(vocab)}
    vector = [(sorted(indices[k] for k in f if k in indices), target) for f,target in examples]
    models = {}
    for label in sorted(set.union(*(t for _,t in examples))):
        positives = sum(label in t for _,t in examples)
        bias = math.log((positives + 1) / (len(rows) - positives + 1))
        weights = [0.] * len(vocab)
        for _ in range(100):
            grad = [0.] * len(vocab)
            intercept = 0.
            for feats, targets in vector:
                z = bias + sum(weights[i] for i in feats)
                error = int(label in targets) - 1 / (1 + math.exp(-max(-40, min(40, z))))
                intercept += error
                for i in feats:
                    grad[i] += error
            bias += .7 * intercept / len(rows)
            weights = [w + .7 * (d / len(rows) - .012 * w) for w,d in zip(weights, grad)]
        models[label] = [round(bias, 7), {k:round(weights[i], 6) for i,k in enumerate(vocab)
                                          if abs(weights[i]) > .005}]
    path = Path("submission/shapes-v8.json")
    write_json(path, models)
    write_json(Path("outputs/v8/shape-fit.json"), {
        "split":"train", "n":len(rows), "features":len(vocab), "properties":len(models),
        "min_databases_per_feature":3, "epochs":100, "learning_rate":.7, "l2":.012,
        "bank_sha256":digest(folder / "train.jsonl"), "train_memory_sha256":digest(folder / "train_memory.jsonl"),
        "model_sha256":digest(path)})


if __name__ == "__main__":
    main()
