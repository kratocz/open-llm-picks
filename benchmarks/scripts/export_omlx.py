"""Turn an oMLX accuracy export into publishable per-question results.

The export (GET /admin/api/bench/accuracy/results) contains the full benchmark
questions and raw model answers. This keeps only what the statistics need:
question id, verdict, token counts and time. The chosen option is left out too,
because together with a correct verdict it would reveal the answer key.

Usage:
  python3 export_omlx.py <data_dir> <export.json> --date YYYY-MM-DD \
      --effort high --effort gpt-oss=medium [--min-questions 100]

Runs already present in <data_dir>/runs.json (same id) are left untouched.
"""
import argparse
import json
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data_dir", type=Path)
    ap.add_argument("export", type=Path)
    ap.add_argument("--date", required=True)
    ap.add_argument("--effort", action="append", required=True,
                    help="reasoning effort, or SUBSTRING=effort for matching models")
    ap.add_argument("--min-questions", type=int, default=100)
    a = ap.parse_args()
    default = next(e for e in a.effort if "=" not in e)
    special = dict(e.split("=", 1) for e in a.effort if "=" in e)

    runs_path, results_path = a.data_dir / "runs.json", a.data_dir / "results.jsonl"
    runs = json.loads(runs_path.read_text()) if runs_path.exists() else []
    known = {(r["model"], r["benchmark"], r["questions"], r["time_s"]) for r in runs}
    ids = {r["run"] for r in runs}
    lines = []
    for r in json.loads(a.export.read_text())["results"]:
        model = r["model_id"].replace("--", "/", 1)
        key = (model, r["benchmark"], r["total"], r["time_s"])
        if r["total"] < a.min_questions or key in known:
            continue
        base = f"{a.date}/{model}/{r['benchmark']}"
        run, n = base, 1
        while run in ids:
            n += 1
            run = f"{base}#{n}"
        ids.add(run)
        runs.append({
            "run": run, "date": a.date, "model": model, "benchmark": r["benchmark"],
            "reasoning_effort": next((v for k, v in special.items() if k in model), default),
            "questions": r["total"], "questions_in_benchmark": r["dataset_total"],
            "correct": r["correct"], "truncated": r["truncated_count"],
            "max_tokens": r["max_tokens"], "sampling": r["sampling_profile"], "time_s": r["time_s"],
        })
        for q in r["question_results"]:
            row = {"run": run, "id": q["id"], "correct": q["correct"], "finish": q["finish_reason"],
                   "prompt_tokens": q["prompt_tokens"], "completion_tokens": q["completion_tokens"],
                   "time_s": q["time_s"]}
            if q["category"]:
                row["category"] = q["category"]
            lines.append(json.dumps(row, ensure_ascii=False, separators=(",", ":")))
    runs_path.write_text(json.dumps(runs, indent=1, ensure_ascii=False) + "\n")
    with results_path.open("a", encoding="utf-8") as fh:
        fh.writelines(line + "\n" for line in lines)
    print(f"added {len(lines)} question rows, {len(runs)} runs in total")


if __name__ == "__main__":
    main()
