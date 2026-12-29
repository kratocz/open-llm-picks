# Same questions in English and Czech

How much does a model lose when you ask in Czech instead of English? I asked 200 questions from [MMLU-ProX-Lite](https://huggingface.co/datasets/li-lab/MMLU-ProX-Lite) in both languages. Both languages have the same questions with the same correct answers, so the results can be paired. They are harder than plain MMLU and have up to ten options.

## Results (2026-12-28, NemoChonk oQ2h on 2026-12-29)

| Model and effort | English | 95% interval | Czech | 95% interval | Mean tokens, English / Czech | Cut off, English / Czech |
|---|---|---|---|---|---|---|
| Qwen4-35B-A3B oQ4e, `high` | 82.5 | 77–87 | 81.0 | 75–86 | 1,418 / 1,123 | 6 / 2 |
| ThinkingCap Qwen4 Multilingual oQ5e, `high` | 82.5 | 77–87 | 83.5 | 78–88 | 741 / 747 | 1 / 0 |
| NemoChonk Nano 95B oQ3e, `high` | 80.5 | 74–85 | 79.5 | 73–85 | 1,671 / 2,054 | 5 / 10 |
| NemoChonk Nano 95B [oQ2h](https://huggingface.co/junmo-k/NemoChonk-Nano-95B-A7B-Preview-oQ2h-mtp), `high` | 82.0 | 76–87 | 79.5 | 73–85 | 1,992 / 2,119 | 10 / 9 |
| gpt-oss-20b MXFP4-Q8, `medium` | 70.5 | 64–76 | 63.5 | 57–70 | 1,326 / 1,573 | 2 / 6 |

Paired on the same questions, where NemoChonk without a build means oQ3e:

| Comparison | Only the first right : only the second right | p |
|---|---|---|
| Qwen4 against gpt-oss, Czech | 40:5 | < 0.0001 |
| Qwen4 against gpt-oss, English | 31:7 | 0.0001 |
| ThinkingCap against gpt-oss, Czech | 45:5 | < 0.0001 |
| ThinkingCap against gpt-oss, English | 32:8 | 0.0002 |
| NemoChonk against gpt-oss, Czech | 39:7 | < 0.0001 |
| NemoChonk against gpt-oss, English | 31:11 | 0.003 |
| NemoChonk against Qwen4, Czech | 12:15 | 0.70 |
| NemoChonk against Qwen4, English | 8:12 | 0.50 |
| NemoChonk against ThinkingCap, Czech | 10:18 | 0.18 |
| NemoChonk against ThinkingCap, English | 8:12 | 0.50 |
| NemoChonk oQ2h against oQ3e, Czech | 13:13 | 1.0 |
| NemoChonk oQ2h against oQ3e, English | 8:5 | 0.58 |
| NemoChonk oQ2h against gpt-oss, Czech | 40:8 | < 0.0001 |
| NemoChonk oQ2h against gpt-oss, English | 31:8 | 0.0003 |
| NemoChonk oQ2h against Qwen4, Czech | 10:13 | 0.68 |
| NemoChonk oQ2h against Qwen4, English | 9:10 | 1.0 |
| NemoChonk oQ2h against ThinkingCap, Czech | 9:17 | 0.17 |
| NemoChonk oQ2h against ThinkingCap, English | 10:11 | 1.0 |
| ThinkingCap against Qwen4, Czech | 11:6 | 0.33 |
| ThinkingCap against Qwen4, English | 7:7 | 1.0 |
| Qwen4, English against Czech | 12:9 | 0.66 |
| ThinkingCap, English against Czech | 9:11 | 0.82 |
| NemoChonk, English against Czech | 10:8 | 0.81 |
| NemoChonk oQ2h, English against Czech | 11:6 | 0.33 |
| gpt-oss, English against Czech | 22:8 | 0.016 |

- **For questions in Czech, both Qwen4 builds and both NemoChonk builds are clearly better than gpt-oss.** They also lead in English.
- **ThinkingCap thinks less than the original Qwen4, and I found no difference in score.** With 200 questions, a difference of a few points could still go unnoticed. In total it used 48% fewer tokens in English and 34% fewer in Czech (95% bootstrap intervals 32–60% and 14–49%, 5,000 resamples of the questions). Part of that comes from Qwen4 answers that ran to the token limit: without the questions cut off in either model it is 41% and 28%. A typical answer gets shorter by less, the median drops from 359 to 276 tokens in English and from 399 to 314 in Czech. The two builds also differ in quantization (oQ5e and oQ4e).
- **NemoChonk is no better here than the much smaller Qwen4 builds, as far as I can tell, and it writes more.** In Czech the oQ3e build used 1.8 times as many tokens as Qwen4 in total (95% bootstrap interval 1.3–2.5). In English the total is not clearly different (1.2 times, 0.9–1.5), but without the questions cut off in either model it is 1.4 times in both languages. It also ran into the token limit 10 times out of 200 in Czech, against 2 for Qwen4.
- **The smaller NemoChonk build (oQ2h, 38.7 GB) scored the same as oQ3e (50.0 GB) here, as far as I can tell.** With 200 questions, a difference of a few points could still go unnoticed, and I have not run the coding test on it. Its token use is not clearly different either: 1.2 times that of oQ3e in English (95% bootstrap interval 0.99–1.45) and the same in Czech (0.9–1.2).
- **Neither the Qwen4 builds nor the NemoChonk builds show a measurable loss in Czech.** With 200 questions, a loss of a few points could still go unnoticed.
- **gpt-oss scores 7 points lower in Czech, but the evidence is not strong.** Part of the gap comes from answers cut off by the token limit. Without the questions that were cut off in either language, it is 19:8 (p = 0.052).
- **It is not proven that gpt-oss loses more than Qwen4 does.** The drops are 7 and 1.5 points, and a sign-flip permutation test on the per-question differences (20,000 draws) gives p = 0.13.

This is multiple choice, so it measures understanding and knowledge. It says nothing about how well a model writes Czech.

## Method

- MacBook Pro with M1 Max and 64 GB, oMLX 0.8.9, temperature 0, four questions at a time.
- The same random 200 of the 588 questions for all models and both languages (seed 42).
- The instruction is in the language of the question.
- The limit was 16,384 tokens including the thinking. An answer that was cut off counts as wrong.
- Models do not always finish with the requested `ANSWER: X`. The script also accepts a translated marker, a bare letter, a boxed letter, and a bold letter in the last paragraph. I added the last three after I had read the unparsed replies of Qwen4 and gpt-oss. They changed gpt-oss from 69.5 to 70.5 in English and from 62.0 to 63.5 in Czech, and did not change the other models.
- One English reply from gpt-oss was a refusal. It counts as wrong.
- The Mac was short of memory and swapping during the ThinkingCap and NemoChonk runs, so do not compare the times in the data between models.

## Run it

It works with any OpenAI-compatible server and downloads the questions by itself. An interrupted run continues where it stopped.

```bash
BASE_URL=http://127.0.0.1:8111/v1 python3 benchmarks/multilingual/prox_bench.py run raw/prox.jsonl --langs en,cs --limit 200 my-model my-model@medium
python3 benchmarks/multilingual/prox_bench.py report raw/prox.jsonl
python3 benchmarks/multilingual/prox_bench.py export raw/prox.jsonl public.jsonl
```

[`results-2026-12-28.jsonl`](results-2026-12-28.jsonl) has one line per question, without the questions, the correct answers and the replies. `report` works on it too. In it, `qwen@high` is Qwen4, `qwen-thinkingcap-multilingual@high` is ThinkingCap, `mistral@high` is NemoChonk oQ3e, `mistral-oq2h@high` is NemoChonk oQ2h and `gpt@medium` is gpt-oss.
