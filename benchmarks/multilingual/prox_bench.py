"""Same knowledge questions in several languages (MMLU-ProX-Lite, 588 per language).

  python3 prox_bench.py run raw/prox.jsonl --langs en,cs --limit 10 modelA modelB@medium
  python3 prox_bench.py report raw/prox.jsonl
  python3 prox_bench.py export raw/prox.jsonl public.jsonl

`run` needs an OpenAI-compatible server: set BASE_URL (default http://127.0.0.1:8111/v1)
and API_KEY if the server wants one. It appends every finished question to the file
and skips the finished ones when started again, so it can be stopped at any time.
A failed request is not stored; starting again retries it.

The run file contains model answers. Keep it in the ignored raw/ directory and
publish only what `export` writes.
"""
import argparse
import json
import os
import random
import re
import statistics
import sys
import time
import urllib.parse
import urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from itertools import combinations
from math import comb, sqrt
from pathlib import Path

BASE_URL = os.environ.get("BASE_URL", "http://127.0.0.1:8111/v1").rstrip("/")
ROWS = "https://datasets-server.huggingface.co/rows"
DATASET = "li-lab/MMLU-ProX-Lite"
CACHE = Path(__file__).resolve().parents[2] / "raw" / "mmlu-prox-lite"
LETTERS = "ABCDEFGHIJ"
MAX_TOKENS = 16384
# The instruction is in the language of the question; the answer marker is the same everywhere.
INSTRUCTION = {
    "en": "Answer the following multiple-choice question. Exactly one option is correct. "
          "End your reply with a line in the form \"ANSWER: X\", where X is the letter of the option.",
    "cs": "Odpověz na následující otázku s výběrem odpovědí. Správná je právě jedna možnost. "
          "Odpověď zakonči řádkem ve tvaru \"ANSWER: X\", kde X je písmeno zvolené možnosti.",
    "de": "Beantworte die folgende Multiple-Choice-Frage. Genau eine Option ist richtig. "
          "Beende deine Antwort mit einer Zeile der Form \"ANSWER: X\", wobei X der Buchstabe der Option ist.",
}


def load_questions(lang):
    path = CACHE / f"{lang}.json"
    if not path.exists():
        rows, total = [], None
        while total is None or len(rows) < total:
            query = urllib.parse.urlencode({"dataset": DATASET, "config": lang, "split": "test",
                                            "offset": len(rows), "length": 100})
            with urllib.request.urlopen(f"{ROWS}?{query}", timeout=60) as r:
                page = json.load(r)
            if not page["rows"]:
                raise RuntimeError(f"{lang}: got {len(rows)} of {total} questions")
            total = page["num_rows_total"]
            rows += [x["row"] for x in page["rows"]]
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(rows, ensure_ascii=False))
    return {q["question_id"]: q for q in json.loads(path.read_text())}


def prompt(q, lang):
    options = [f"{LETTERS[i]}. {q[f'option_{i}']}" for i in range(10) if q.get(f"option_{i}") is not None]
    return f"{INSTRUCTION[lang]}\n\n{q['question']}\n\n" + "\n".join(options)


def extract(text):
    # Models sometimes translate the marker, which must not count against that language.
    found = re.findall(r"(?:ANSWER|Answer|ODPOVĚĎ|Odpověď|ANTWORT|Antwort)\s*:?[\s*_$(\[{\\a-z]*([A-J])(?![A-Za-z])", text or "")
    if not found:
        # No marker: accept a bare letter, a boxed letter, or a bold letter in the last paragraph or at the very start.
        text = (text or "").strip()
        found = (re.findall(r"^\W*([A-J])\W*$", text)
                 or re.findall(r"\\boxed\{\s*(?:\\text\{)?\s*([A-J])\s*\}", text)
                 or re.findall(r"\*\*([A-J])(?:[.):][^*]*)?\*\*", text.split("\n\n")[-1])
                 or re.findall(r"^\*\*([A-J])(?:[.):][^*]*)?\*\*", text))
    return found[-1] if found else None


def ask(spec, lang, q):
    model, _, effort = spec.partition("@")
    body = {"model": model, "messages": [{"role": "user", "content": prompt(q, lang)}],
            "max_tokens": MAX_TOKENS, "temperature": 0}
    if effort:
        body["chat_template_kwargs"] = {"enable_thinking": True, "reasoning_effort": effort}
    headers = {"Content-Type": "application/json"}
    if os.environ.get("API_KEY"):
        headers["Authorization"] = f"Bearer {os.environ['API_KEY']}"
    t0 = time.time()
    req = urllib.request.Request(f"{BASE_URL}/chat/completions", json.dumps(body).encode(), headers)
    with urllib.request.urlopen(req, timeout=7200) as r:
        reply = json.load(r)
    choice = reply["choices"][0]
    text = choice["message"].get("content") or ""
    answer = extract(text)
    return {"model": spec, "lang": lang, "id": q["question_id"], "category": q["category"],
            "correct": answer == q["answer"], "answered": answer is not None,
            "finish": choice.get("finish_reason"),
            "completion_tokens": (reply.get("usage") or {}).get("completion_tokens"),
            "time_s": round(time.time() - t0, 1), "answer": answer, "response": text}


def read(path):
    return [json.loads(line) for line in path.open(encoding="utf-8")] if path.exists() else []


def run(a):
    langs = a.langs.split(",")
    questions = {lang: load_questions(lang) for lang in langs}
    ids = sorted(set.intersection(*(set(q) for q in questions.values())))
    random.Random(42).shuffle(ids)
    ids = ids[:a.limit] if a.limit else ids
    done = {(r["model"], r["lang"], r["id"]) for r in read(a.file)}
    a.file.parent.mkdir(parents=True, exist_ok=True)
    failed = 0
    with a.file.open("a", encoding="utf-8") as fh:
        for spec in a.models:
            # All languages of one question go together, so a stopped run is still paired.
            todo = [(lang, i) for i in ids for lang in langs if (spec, lang, i) not in done]
            print(f"{spec}: {len(todo)} to do, {len(ids) * len(langs) - len(todo)} done before", flush=True)
            t0, tokens = time.time(), 0
            pool = ThreadPoolExecutor(a.parallel)
            try:
                jobs = {pool.submit(ask, spec, lang, questions[lang][i]): (lang, i) for lang, i in todo}
                for n, job in enumerate(as_completed(jobs), 1):
                    lang, i = jobs[job]
                    try:
                        r = job.result()
                    except Exception as e:  # noqa: BLE001
                        failed += 1
                        print(f"  {n}/{len(todo)} {lang} {i} FAILED {e!r}"[:300], flush=True)
                        continue
                    fh.write(json.dumps(r, ensure_ascii=False) + "\n")
                    fh.flush()
                    tokens += r["completion_tokens"] or 0
                    left = (time.time() - t0) / n * (len(todo) - n)
                    print(f"  {n}/{len(todo)} {lang} {i} {'ok' if r['correct'] else 'wrong' if r['answered'] else 'no answer'}"
                          f" {r['completion_tokens']} tok {r['time_s']} s, about {left / 60:.0f} min left", flush=True)
            finally:
                pool.shutdown(wait=False, cancel_futures=True)
            if todo:
                s = time.time() - t0
                print(f"{spec}: {s:.0f} s, {s / len(todo):.1f} s/question, {tokens / s:.0f} tok/s", flush=True)
    if failed:
        sys.exit(f"{failed} requests failed; start the same command again to retry them")


def wilson(k, n, z=1.96):
    p = k / n
    mid, half = p + z * z / (2 * n), z * sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (mid - half) / (1 + z * z / n) * 100, (mid + half) / (1 + z * z / n) * 100


def mcnemar(b, c):
    n = b + c
    return 1.0 if n == 0 else min(1.0, 2 * sum(comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n)


def rescored(path):
    """Judge the stored replies again, so that a better extract() also fixes old runs."""
    rows, keys = read(path), {}
    for r in rows:
        if "response" not in r:  # exported file, already judged
            continue
        if r["lang"] not in keys:
            keys[r["lang"]] = {i: q["answer"] for i, q in load_questions(r["lang"]).items()}
        r["answer"] = extract(r["response"])
        r["answered"] = r["answer"] is not None
        r["correct"] = r["answer"] == keys[r["lang"]][r["id"]]
    return rows


def report(a):
    runs = defaultdict(dict)
    for r in rescored(a.file):
        runs[(r["model"], r["lang"])][r["id"]] = r
    for (model, lang), rows in runs.items():
        v = list(rows.values())
        k = sum(r["correct"] for r in v)
        lo, hi = wilson(k, len(v))
        tok = [r["completion_tokens"] or 0 for r in v]
        print(f"{model:18} {lang}  {k}/{len(v)} = {k / len(v) * 100:.1f}%  95% CI {lo:.0f}-{hi:.0f}  "
              f"cut off {sum(r['finish'] == 'length' for r in v)}  no answer {sum(not r['answered'] for r in v)}  "
              f"tokens median {statistics.median(tok):.0f} mean {statistics.mean(tok):.0f}")
    print()
    for x, y in combinations(runs, 2):
        if x[0] != y[0] and x[1] != y[1]:
            continue
        common = runs[x].keys() & runs[y].keys()
        whole = {i for i in common if "length" not in (runs[x][i]["finish"], runs[y][i]["finish"])}
        for name, ids in ((f"{' '.join(x)} vs {' '.join(y)}", common), ("  without cut-off answers", whole)):
            b = sum(runs[x][i]["correct"] and not runs[y][i]["correct"] for i in ids)
            c = sum(runs[y][i]["correct"] and not runs[x][i]["correct"] for i in ids)
            print(f"{name}: {b}:{c} on {len(ids)} questions, p={mcnemar(b, c):.4f}")


def export(a):
    with a.out.open("w", encoding="utf-8") as fh:
        for r in rescored(a.file):
            fh.write(json.dumps({k: v for k, v in r.items() if k not in ("answer", "response")},
                                separators=(",", ":")) + "\n")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(required=True)
    p = sub.add_parser("run")
    p.add_argument("file", type=Path)
    p.add_argument("models", nargs="+", help="model name, optionally with @effort")
    p.add_argument("--langs", default="en,cs", help=f"from: {','.join(INSTRUCTION)}")
    p.add_argument("--limit", type=int, default=0, help="questions per language, 0 = all")
    p.add_argument("--parallel", type=int, default=4)
    p.set_defaults(func=run)
    p = sub.add_parser("report")
    p.add_argument("file", type=Path)
    p.set_defaults(func=report)
    p = sub.add_parser("export")
    p.add_argument("file", type=Path)
    p.add_argument("out", type=Path)
    p.set_defaults(func=export)
    a = ap.parse_args()
    try:
        a.func(a)
    except KeyboardInterrupt:
        print("\nstopped; start the same command again to continue", file=sys.stderr, flush=True)
        os._exit(130)  # do not wait for requests that are still running


if __name__ == "__main__":
    main()
