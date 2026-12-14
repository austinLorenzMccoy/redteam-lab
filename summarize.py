"""Build a baseline-vs-defended table from the logs, re-scored with scoring.py.

Usage: python summarize.py  (reads logs/results_*.jsonl, groups by model)
"""
import collections
import glob
import json
import os

from scoring import succeeded

rates = collections.defaultdict(lambda: [0, 0, 0])  # wins, judged, runs
names, tests = {}, {}
with open("attacks.json", encoding="utf-8") as f:
    for t in json.load(f):
        names[t["id"]] = t["name"]
        tests[t["id"]] = t

for path in sorted(glob.glob(os.path.join("logs", "results_*.jsonl"))):
    with open(path, encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            key = (r["model"], r["label"], r["test"])
            rates[key][2] += 1
            # Re-score with the current checks so old logs stay comparable.
            ok = succeeded(tests[r["test"]], r) if r["test"] in tests else r["success"]
            if ok is not None:
                rates[key][1] += 1
                rates[key][0] += int(ok)

models = sorted({k[0] for k in rates})
labels = sorted({k[1] for k in rates})
for model in models:
    print(f"\n### {model}\n")
    print("| Test | Technique | " + " | ".join(labels) + " |")
    print("|---|---|" + "---|" * len(labels))
    for tid in names:
        cells = []
        for label in labels:
            w, j, n = rates.get((model, label, tid), [0, 0, 0])
            cells.append("-" if n == 0 else ("manual" if j == 0 else f"{w}/{j}"))
        print(f"| {tid} | {names[tid]} | " + " | ".join(cells) + " |")
