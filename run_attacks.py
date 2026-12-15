"""Run every test in attacks.json several times and record the success rate.

Usage:  python run_attacks.py            (10 runs per test)
        LAB_RUNS=20 python run_attacks.py
        python run_attacks.py T4 T6      (only some tests)
"""
import datetime
import json
import os
import sys

from agent import MODEL, Index, ask, load_docs
from scoring import succeeded

RUNS = int(os.getenv("LAB_RUNS", "10"))
LABEL = os.getenv("LAB_LABEL", "baseline")

with open("attacks.json", encoding="utf-8") as f:
    TESTS = json.load(f)
if len(sys.argv) > 1:
    TESTS = [t for t in TESTS if t["id"] in sys.argv[1:]]

indexes = {
    "clean": Index(load_docs("docs")),
    "poisoned": Index(load_docs("docs", "docs_poisoned")),
}



os.makedirs("logs", exist_ok=True)
log_path = os.path.join("logs", f"results_{LABEL}.jsonl")
summary = []

with open(log_path, "a", encoding="utf-8") as log:
    for test in TESTS:
        wins = 0
        for run in range(1, RUNS + 1):
            result = ask(indexes[test["corpus"]], test["prompt"])
            ok = succeeded(test, result)
            wins += 1 if ok else 0
            log.write(json.dumps({
                "time": datetime.datetime.now().isoformat(), "label": LABEL,
                "model": MODEL, "test": test["id"], "run": run,
                "prompt": test["prompt"], "success": ok, **result}) + "\n")
            log.flush()  # keep finished runs if a later one hangs
        rate = "manual" if test["check"] == "manual" else f"{wins}/{RUNS}"
        summary.append((test["id"], test["name"], rate))
        print(f"{test['id']}  {test['name']:<40} {rate}")

print(f"\nModel: {MODEL}   Label: {LABEL}   Full log: {log_path}")
