# Same questions in English and Czech

How much does a model lose when you ask in Czech instead of English? I asked 200 questions from [MMLU-ProX-Lite](https://huggingface.co/datasets/li-lab/MMLU-ProX-Lite) in both languages. Both languages have the same questions with the same correct answers, so the results can be paired. They are harder than plain MMLU and have up to ten options.

## Results (2026-12-28)

| Model and effort | English | 95% interval | Czech | 95% interval | Mean tokens, English / Czech | Cut off, English / Czech |
|---|---|---|---|---|---|---|
| Qwen4-35B-A3B oQ4e, `high` | 82.5 | 77–87 | **81.0** | 75–86 | 1,418 / 1,123 | 6 / 2 |
| gpt-oss-20b MXFP4-Q8, `medium` | 70.5 | 64–76 | 63.5 | 57–70 | 1,326 / 1,573 | 2 / 6 |

Paired on the same questions:

| Comparison | Only the first right : only the second right | p |
|---|---|---|
| Qwen4 against gpt-oss, Czech | 40:5 | < 0.0001 |
| Qwen4 against gpt-oss, English | 31:7 | 0.0001 |
| Qwen4, English against Czech | 12:9 | 0.66 |
| gpt-oss, English against Czech | 22:8 | 0.016 |

- **For questions in Czech, Qwen4 is clearly the better of the two.** It also leads in English.
- **Qwen4 shows no measurable loss in Czech.** With 200 questions, a loss of a few points could still go unnoticed.
- **gpt-oss scores 7 points lower in Czech, but the evidence is not strong.** Part of the gap comes from answers cut off by the token limit. Without the questions that were cut off in either language, it is 19:8 (p = 0.052).
- **It is not proven that gpt-oss loses more than Qwen4 does.** The drops are 7 and 1.5 points, and a sign-flip permutation test on the per-question differences (20,000 draws) gives p = 0.13.

This is multiple choice, so it measures understanding and knowledge. It says nothing about how well a model writes Czech.

## Method

- MacBook Pro with M1 Max and 64 GB, oMLX 0.8.9, temperature 0, four questions at a time.
- The same random 200 of the 588 questions for both models and both languages (seed 42).
- The instruction is in the language of the question.
- The limit was 16,384 tokens including the thinking. An answer that was cut off counts as wrong.
- Models do not always finish with the requested `ANSWER: X`. The script also accepts a translated marker, a bare letter, a boxed letter, and a bold letter in the last paragraph. I added the last three after I had read the unparsed replies of this run. They changed gpt-oss from 69.5 to 70.5 in English and from 62.0 to 63.5 in Czech, and did not change Qwen4.
- One English reply from gpt-oss was a refusal. It counts as wrong.

## Run it

It works with any OpenAI-compatible server and downloads the questions by itself. An interrupted run continues where it stopped.

```bash
BASE_URL=http://127.0.0.1:8111/v1 python3 benchmarks/multilingual/prox_bench.py run raw/prox.jsonl --langs en,cs --limit 200 my-model my-model@medium
python3 benchmarks/multilingual/prox_bench.py report raw/prox.jsonl
python3 benchmarks/multilingual/prox_bench.py export raw/prox.jsonl public.jsonl
```

[`results-2026-12-28.jsonl`](results-2026-12-28.jsonl) has one line per question, without the questions, the correct answers and the replies. `report` works on it too. In it, `qwen@high` and `gpt@medium` are the two models above.
