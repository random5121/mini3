"""Run controlled validation ablations through the unchanged official CLI."""

import argparse
from collections import Counter
from dataclasses import asdict
import json
import os
from pathlib import Path
import subprocess
import sys

from sql_repair_v2.agent import EXAMPLE_RULES, SCHEMA_RULES, RepairConfig, StructuralRepairAgent, load_config

FAMILIES = (*SCHEMA_RULES, *EXAMPLE_RULES)
VARIANTS = ("off", *FAMILIES, "all")
EXPORT = Path(__file__).resolve().parent
PROJECT = EXPORT.parent


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def repair_details(document):
    """Collect recorded structural checks; no tool execution or label access."""
    details = []
    for prediction in document["predictions"]:
        checks = [event for event in prediction["trace"] if event["tool"] == "check"]
        hint = next((event for event in prediction["trace"] if event["tool"] == "repair_hint"), {})
        baseline = {checks[0]["sql"]} if checks else set()
        baseline.update(sql for sql in hint.get("observation", []) if isinstance(sql, str))
        for event in checks:
            if event["sql"] not in baseline:
                details.append({"id": prediction["id"], "sql": event["sql"],
                                "matches_example": bool(event["observation"].get("matches_example")),
                                "error": event["observation"].get("error"),
                                "submitted": prediction["sql"] == event["sql"]})
    return details


def explain_details(document, config):
    # Load inputs through the official loader; it checks the bank hashes and
    # never imports grading references. Database access is solely in the CLI.
    # Direct execution sets sys.path[0] to submission/, so explicitly make the
    # official package importable for this offline report helper as well.
    if str(PROJECT) not in sys.path:
        sys.path.insert(0, str(PROJECT))
    from mp3_sql.common import load_bank
    rows, _, _ = load_bank("validation", PROJECT / "mp3_sql" / "data")
    inputs = {row["id"]: row for row in rows}
    details = repair_details(document)
    by_identity = {(item["id"], item["sql"]): item for item in details}
    for prediction in document["predictions"]:
        row = inputs[prediction["id"]]
        agent = StructuralRepairAgent(config)
        prefix = []
        for event in prediction["trace"]:
            identity = (prediction["id"], event.get("sql"))
            if event["tool"] == "check" and identity in by_identity:
                observation = {"task": {"id": row["id"], "question": row["question"]},
                               "issue_sql": row["issue_sql"], "example": row["example"],
                               "ordered": row["ordered"], "history": prefix,
                               "remaining": document["budget"] - len(prefix)}
                candidate = next((candidate for candidate in agent.explain_candidates(observation)
                                  if candidate.sql == event["sql"]), None)
                if candidate is not None:
                    by_identity[identity].update(family=candidate.family,
                                                 reason=candidate.reason, priority=candidate.priority)
            prefix = [*prefix, event]
    return details


def summarize(output, variants):
    baseline_path = PROJECT / "outputs" / "v1" / "validation-score.json"
    baseline = read_json(baseline_path) if baseline_path.is_file() else None
    summary = []
    for name in variants:
        folder = output / name
        prediction_path, score_path = folder / "validation.json", folder / "validation-score.json"
        if not (prediction_path.is_file() and score_path.is_file()):
            continue
        document, score = read_json(prediction_path), read_json(score_path)
        if document["split"] != "validation" or score["split"] != "validation":
            raise ValueError("Ablation summary accepts validation outputs only")
        config_path = folder / "config.json"
        config = load_config(config_path) if config_path.is_file() else RepairConfig()
        details = explain_details(document, config)
        write_json(folder / "repair-details.json", details)
        row = {"variant": name, "correct": score["correct"], "n": score["n"],
               "accuracy": score["accuracy"], "mean_tool_calls": score["mean_tool_calls"],
               "max_tool_calls": max(item["tool_calls"] for item in document["predictions"]),
               "prediction_seconds": document["prediction_seconds"],
               "scoring_seconds": score["scoring_seconds"],
               "repair_checks": len(details),
               "checks_by_family": dict(Counter(item.get("family", "unattributed") for item in details))}
        if baseline and baseline["bank_sha256"] == score["bank_sha256"]:
            old = {item["id"]: item["passed"] for item in baseline["per_question"]}
            row["rescued_ids"] = [item["id"] for item in score["per_question"]
                                  if item["passed"] and not old[item["id"]]]
            row["regressed_ids"] = [item["id"] for item in score["per_question"]
                                    if not item["passed"] and old[item["id"]]]
        summary.append(row)
    write_json(output / "summary.json", summary)
    return summary


def run_cli(arguments, log_path):
    environment = os.environ.copy()
    environment["PYTHONPATH"] = str(EXPORT) + os.pathsep + environment.get("PYTHONPATH", "")
    command = [sys.executable, "-X", "utf8", "-m", *arguments]
    result = subprocess.run(command, cwd=PROJECT, env=environment,
                            capture_output=True, text=True, encoding="utf-8")
    log_path.write_text(result.stdout + result.stderr, encoding="utf-8")
    if result.returncode:
        raise RuntimeError(f"Official CLI failed; see {log_path}\n{result.stderr}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variants", nargs="+", choices=VARIANTS, default=list(VARIANTS))
    parser.add_argument("--output-dir", type=Path, default=Path("outputs/v2"))
    parser.add_argument("--audit-public-matches", action="store_true")
    parser.add_argument("--max-repair-checks", type=int, choices=range(6), default=5)
    parser.add_argument("--summarize-only", action="store_true")
    args = parser.parse_args()
    output = (PROJECT / args.output_dir).resolve()
    if not args.summarize_only:
        for name in dict.fromkeys(args.variants):
            folder = output / name
            folder.mkdir(parents=True, exist_ok=True)
            values = asdict(RepairConfig())
            values.update({family: name == "all" or name == family for family in FAMILIES})
            values["repair_on_public_match"] = args.audit_public_matches
            values["max_repair_checks"] = args.max_repair_checks
            write_json(folder / "config.json", values)
            print(f"Running validation variant: {name}", flush=True)
            run_cli(["mp3_sql.predict", "--split", "validation", "--method", str(EXPORT / "submission_v2.py"),
                     "--checkpoint", str(folder / "config.json"), "--workers", "4", "--output",
                     str(folder / "validation.json")], folder / "prediction.log")
            run_cli(["mp3_sql.score", "--split", "validation", "--predictions", str(folder / "validation.json"),
                     "--workers", "4", "--output", str(folder / "validation-score.json")], folder / "score.log")
            score = read_json(folder / "validation-score.json")
            print(f"  {score['correct']}/{score['n']} ({score['accuracy']:.2f}%)", flush=True)
    summary = summarize(output, args.variants)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
