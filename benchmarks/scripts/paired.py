"""Compare models that answered the same questions.

Usage: python3 paired.py <benchmark> [text ...]
Example: python3 paired.py livecodebench 2026-12-24

Uses every run of the benchmark whose id contains all given texts. Prints the
score with a 95% Wilson interval, the score under smaller token budgets, and an
exact two-sided McNemar test for each pair.
"""
import json
import statistics
import sys
from itertools import combinations
from math import comb, sqrt
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"


def wilson(k, n, z=1.96):
    p = k / n
    mid, half = p + z * z / (2 * n), z * sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (mid - half) / (1 + z * z / n) * 100, (mid + half) / (1 + z * z / n) * 100


def mcnemar(b, c):
    n = b + c
    return 1.0 if n == 0 else min(1.0, 2 * sum(comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n)


def main():
    bench, texts = sys.argv[1], sys.argv[2:]
    runs = [r for r in json.loads((DATA / "runs.json").read_text())
            if r["benchmark"] == bench and all(t in r["run"] for t in texts)]
    if not runs:
        sys.exit("no matching runs")
    rows = {r["run"]: {} for r in runs}
    with (DATA / "results.jsonl").open(encoding="utf-8") as fh:
        for line in fh:
            q = json.loads(line)
            if q["run"] in rows:
                rows[q["run"]][q["id"]] = q
    common = set.intersection(*(set(v) for v in rows.values()))
    print(f"{bench}: {len(common)} questions answered by all {len(runs)} runs\n")
    for r in runs:
        v = [rows[r["run"]][i] for i in common]
        k, tok = sum(q["correct"] for q in v), [q["completion_tokens"] or 0 for q in v]
        lo, hi = wilson(k, len(v))
        cut = sum(q["finish"] == "length" for q in v)
        budget = " ".join(f"<={b}:{sum(q['correct'] and (q['completion_tokens'] or 0) <= b for q in v)}"
                          for b in (500, 1000, 2000, 4000, 8000, 16384))
        print(f"{r['run']} (effort {r['reasoning_effort']}, limit {r['max_tokens']})\n"
              f"  {k / len(v) * 100:.1f}%  95% CI {lo:.0f}-{hi:.0f}  cut off {cut}  "
              f"tokens median {statistics.median(tok):.0f} mean {statistics.mean(tok):.0f}  "
              f"{r['time_s'] / r['questions']:.1f} s/question\n  correct within budget {budget}")
    print()
    for a, b in combinations(rows, 2):
        x = sum(rows[a][i]["correct"] and not rows[b][i]["correct"] for i in common)
        y = sum(rows[b][i]["correct"] and not rows[a][i]["correct"] for i in common)
        print(f"{a}  vs  {b}: {x}:{y}  p={mcnemar(x, y):.4f}")


if __name__ == "__main__":
    main()
