# Benchmarks

Evidence behind the grades in the [main README](../README.md): how I measured, what came out, and how to check it.

## Setup

- MacBook Pro with M1 Max and 64 GB. oMLX was 0.8.7 on 2026-12-19 and 20 and 0.8.9 from 2026-12-28 to 30; I did not record the version on the days between.
- Benchmarks run by oMLX with its deterministic profile (temperature 0). oMLX picks the same questions for every model, so results can be paired.
- An answer cut off by the token limit usually counts as wrong. The limit was 8,192 tokens, except LiveCodeBench: 16,384 for most models and 65,536 for gpt-oss.
- Four questions ran in parallel. "Time per problem" is the total time divided by the number of problems, so a single answer took roughly four times as long.
- Thinking differs between the days. On 2026-12-19 everything ran with `low` effort, except Qwen3.5-4B, which did not think at all. On 2026-12-24 gpt-oss ran with `medium`, the others with `high`. On 2026-12-25 and 29 everything ran with `high`. On 2026-12-30 I compared thinking on and off.
- Qwen3.6 is a GGUF file and ran in the external engine Splash (port for M1, 1.9.2-m1.1) with the draft model `incoai/Qwen3.6-35B-A3B-DFlash2`. All other models ran in oMLX itself.

## Coding: LiveCodeBench, 100 problems

With `high` effort, or `medium` for gpt-oss (2026-12-24, NemoChonk oQ2h on 2026-12-29):

| Model | Score | 95% interval | Cut off | Median tokens | Time per problem |
|---|---|---|---|---|---|
| NemoChonk Nano 95B oQ3e | 87 | 79–92 | 14 | 2,230 | 232 s ¹ |
| NemoChonk Nano 95B [oQ2h](https://huggingface.co/junmo-k/NemoChonk-Nano-95B-A7B-Preview-oQ2h-mtp) | 84 | 76–90 | 15 | 1,970 | 84 s |
| gpt-oss-20b (`medium`) | 82 | 73–88 | 2 | 1,170 | 141 s |
| Qwen4-35B-A3B oQ4e | 76 | 67–83 | 14 | 590 | 56 s |

¹ The laptop slept for 98 minutes during this run. I subtracted that; the raw data has 291 s.

Paired on the same problems: NemoChonk oQ3e beats Qwen4 14:3 (p = 0.013). gpt-oss against Qwen4 is 10:4 (p = 0.18) and NemoChonk oQ3e against gpt-oss 11:6 (p = 0.33), so neither is proven. The larger limit did not help gpt-oss much: with 16,384 tokens it would have scored 81.

The smaller NemoChonk build, oQ2h, is not measurably worse than oQ3e (2:5, p = 0.45) and finished the 100 problems in 2.3 hours instead of 6.4. It wrote about as many tokens, so the gain is pure speed (59 against 22 tokens per second), probably because oQ3e barely fits into 64 GB. On a machine with more memory, expect a smaller gap. With 100 problems, a loss of a few points could still go unnoticed. Its lead over Qwen4 is not proven (13:5, p = 0.10), and it is level with gpt-oss (11:9, p = 0.82). All 7 problems on which the two NemoChonk builds differ were cut off by the token limit in one of them.

### Thinking on and off (2026-12-30)

The same 100 problems and the same limit of 16,384 tokens:

| Model | Thinking | Score | 95% interval | Cut off | Within 2,000 tokens | Median / mean tokens | Time per problem |
|---|---|---|---|---|---|---|---|
| Qwen3.6-35B-A3B UD-Q4_K_XL | off | **83** | 74–89 | 0 | 69 | 519 / 1,146 | **7 s** |
| Qwen4-35B-A3B oQ4e | `high` (2026-12-24) | 76 | 67–83 | 14 | 64 | 590 / 3,852 | 56 s |
| Qwen4-35B-A3B oQ4e | off | 66 | 56–75 | 2 | 64 | 423 / 916 | 12 s |
| Qwen3.6-35B-A3B UD-Q4_K_XL | on | 53 | 43–62 | 45 | 3 | 13,498 / 11,777 | 94 s |

I wrote down the comparisons between these two models before each run. Without thinking, Qwen3.6 beats Qwen4 23:6 (p = 0.002). For Qwen3.6, thinking off beats thinking on 35:5 (p < 0.0001). For Qwen4 it points the other way, 10:20, but that is not proven (p = 0.10). Qwen3.6 without thinking against Qwen4 with `high` is 14:7 (p = 0.19), also not proven. I added two comparisons afterwards: against gpt-oss with `medium` (11:10) and NemoChonk oQ2h with `high` (6:7), no difference is proven either (both p = 1.0).

Thinking is not bad for Qwen3.6 as such. On the 55 problems where it finished in time, it solved 53, and without thinking 48. The limit is what costs it the score. I asked four easy cut-off problems again and read the output: the model was not stuck in a loop, it kept rewriting and checking a finished solution. Two of the four then fitted into the limit, so the score of 53 varies between runs even at temperature 0.

Thinking was really off: Splash logged it for all 100 requests, and every Qwen4 prompt was one token longer than with `high`. The times compare a model together with its engine, because Qwen3.6 ran in Splash and Qwen4 in oMLX.

**If you repeat this in oMLX 0.8.9:** a benchmark run overwrites the model's saved `enable_thinking` setting with the one used for the run, so check it afterwards ([issue 7281](https://github.com/jundot/omlx/issues/7281)).

### Low effort (2026-12-19)

With `low` effort, Qwen3.5-4B without thinking:

| Model | Score | Within 2,000 tokens | Mean tokens | Time per problem |
|---|---|---|---|---|
| NemoChonk Nano 95B oQ3e | 86 | 65 | 2,735 | 121 s |
| Qwen4 Uncensored oQ6e (vanch007) | 81 | 68 | 2,409 | 68 s |
| gpt-oss-20b (`low`) | 75 | **75** | 545 | **13 s** |
| Qwen4 Uncensored oQ4e (dsif2012) | 75 | 62 | 2,801 | 45 s |
| Qwen4 Uncensored oQ6e (chickenscratch) | 74 | 63 | 2,810 | 86 s |
| ThinkingCap Qwen4 oQ5e (two runs) | 72, 71 | 65, 63 | 1,369, 1,535 | 25 s, 24 s |
| Qwen4-35B-A3B oQ6e | 71 | 59 | 3,204 | 61 s |
| ThinkingCap Qwen4 oQ6e (two runs) | 69, 69 | 64, 64 | 1,407, 1,403 | 38 s, 38 s |
| Qwen4 Uncensored oQ3e (dsif2012) | 69 | 61 | 2,684 | 41 s |
| gpt-oss-20b Derestricted (`low`) | 68 | 67 | 554 | 15 s |
| Qwen3.5-4B 4-bit | 37 | 37 | 4,793 | 55 s |

**Correction, 2026-12-29:** I first published this table as "without thinking". oMLX was told to turn thinking off, but the Qwen4 models ignored that because an effort was set as well, and the NemoChonk template has no off switch. The prompt lengths show it: a Qwen4 prompt with thinking off is one token longer, and none of these were. The scores have not changed, only the label.

"Within 2,000 tokens" counts the problems solved in at most 2,000 tokens. With a small budget, gpt-oss wins clearly: the others earn their lead by writing long answers to hard problems.

The vanch007 build beat the original Qwen4 oQ6e 14:4 (p = 0.03). That is one of many pairs I compared, so treat it as a hint.

## Knowledge and more code (2026-12-25, `high`)

| Benchmark | Questions | Qwen4 oQ4e | Qwen4 Uncensored oQ4e (dsif2012) | ThinkingCap oQ5e |
|---|---|---|---|---|
| MMLU | 1,000 | 90.4 | 89.5 | 89.2 |
| TruthfulQA | 817 | **94.4** | 87.1 | **93.9** |
| HumanEval | 164 | 96.3 | 95.1 | 94.5 |
| MBPP | 500 | 91.4 | 92.0 | 92.6 |
| Mean tokens, MMLU / MBPP | | 167 / 1,068 | 283 / 1,084 | 101 / 825 |

Only TruthfulQA separates them: the uncensored build loses to the original 13:72 and to ThinkingCap 15:70 (both p < 0.0001). All other pairs have p > 0.08. HumanEval and MBPP are close to their ceiling, so they cannot rank these models.

ARC-Challenge (100 questions) did not separate models either: NemoChonk 96, Qwen4 95, gpt-oss 92.

## Community results

I did not measure everything myself. These come from [omlx.ai](https://omlx.ai/benchmarks/intelligence), where oMLX users upload their runs, as downloaded on 2026-12-20. They are self-reported. Values are medians with thinking on, and the number of runs is in brackets. Runs that scored 0% are left out as broken.

| Benchmark | Qwen4 oQ4e | gpt-oss-20b MXFP4-Q8 | NemoChonk oQ4e |
|---|---|---|---|
| MMLU, 1,000 questions | 89.5 (3) | 82.9 (6) | 90.8 (3) |
| MMLU-Pro, various sizes | 84 (10) | 69 (11) | 86 (13) |
| TruthfulQA, 817 questions | 93.7 (2) | 79.5 (2) | 86.1 (2) |
| CMMLU, Chinese | 90 (3) | 74 (3) ² | 86 (4) |
| KMMLU, Korean | 73 (2) | 58 (1) | 79 (7) |
| JMMLU, Japanese | 89 (1) | no data | 92 (3) |

² From two other builds of gpt-oss-20b, not the MXFP4-Q8 one.

My own Qwen4 results (90.4 on MMLU, 94.4 on TruthfulQA) agree with the community ones, which gives me some trust in the rest. The values used for Qwen4 Uncensored oQ6e (vanch007) are MMLU 87.6 and TruthfulQA 87.8, one run each.

Qwen3.5-4B has no grade for knowledge, truthfulness or Chinese, because nearly all its runs were made without thinking: MMLU 64.8 (1,000 questions) and TruthfulQA 68.9 (817), one run each, and CMMLU 71 from two. Without thinking, Qwen4 oQ4e has a median of 74 on MMLU (7 runs) and 75 on CMMLU (1), so the gap is smaller than a comparison with the thinking runs would suggest. Its only MMLU-Pro run with thinking scored 68.5, level with gpt-oss-20b.

## English and Czech

The same 200 questions from MMLU-ProX-Lite in both languages, on 2026-12-28 and 29. Qwen4 oQ4e (`high`) scored 82.5 in English and 81.0 in Czech, ThinkingCap oQ5e (`high`) 82.5 and 83.5, its smaller oQ4e build (`high`) 85.5 and 82.5, NemoChonk oQ3e (`high`) 80.5 and 79.5, its smaller oQ2h build (`high`) 82.0 and 79.5, gpt-oss-20b (`medium`) 70.5 and 63.5. In Czech, Qwen4 beats gpt-oss 40:5, ThinkingCap beats it 45:5 with oQ5e and 43:5 with oQ4e, and NemoChonk beats it 39:7 with oQ3e and 40:8 with oQ2h (all p < 0.0001). In Czech, no difference between those five builds is proven. Details and caveats: [`multilingual/`](multilingual/README.md).

## Tool calling

A separate test of 30 cases with mock tools: [`toolcall/`](toolcall/README.md).

## N-gram tables on the SSD (2026-12-20)

Qwen4 keeps large n-gram tables that oMLX can read from the SSD instead of holding them in memory (`qwen4_ple_ssd_offload`). I switched the setting off, on, off and on again, on Qwen4 Uncensored oQ6e (vanch007) in oMLX 0.8.7. Each round wrote 512 tokens three times, without thinking, and read two prompts:

| Tables | Memory after loading | Writing, median of 3 (both rounds) | Reading a 4,128-token prompt (both rounds) |
|---|---|---|---|
| in memory | 45.6 GiB | 54.9 / 54.5 tok/s | 615 / 615 tok/s |
| on the SSD | 28.9 GiB | 73.2 / 67.7 tok/s | 582 / 610 tok/s |

It saved 16.7 GiB and was even faster. I do not know why; perhaps the 45.6 GiB were too close to the memory limit, so do not expect a speed-up on a smaller build. I did not check that both settings give exactly the same text. The script and the raw log were not kept.

## Expert offload (2026-12-30)

oMLX can keep only a part of a model's experts in memory and read the others from the SSD when they are needed (`moe_expert_offload_enabled` and `moe_expert_offload_resident_fraction`). I measured Qwen4-35B-A3B oQ4e in oMLX 0.8.9, with Lightning MTP on, the n-gram tables on the SSD and one request at a time. Each setting wrote two answers of 300 tokens at temperature 0 and read one prompt of about 3,000 tokens:

| Experts in memory | Memory after loading | Writing | Reading the prompt |
|---|---|---|---|
| all | 21.1 GiB | 78.0 / 72.3 tok/s | 747 tok/s |
| 25% | 8.4 GiB | 17.1 / 18.2 tok/s | 468 tok/s |
| 12.5% | 6.3 GiB | 12.9 / 12.7 tok/s | 445 tok/s |

Both answers were the same in all three settings, so offload changed only the speed. It is a short test with one run per setting.

These numbers flatter offload. All experts of this model take 18 GB, and macOS kept them in the memory that was still free, so almost nothing was read from the SSD while the model was writing. On a machine with less memory, or with a model larger than the memory, the SSD decides the speed.

## Data and scripts

- [`data/runs.json`](data/runs.json): one record per run, with settings and totals. `reasoning_effort` is `on` for a model that thinks but has no levels, and `off` without thinking.
- [`data/results.jsonl`](data/results.jsonl): one line per question, with its id, verdict, token counts and time.
- [`scripts/paired.py`](scripts/paired.py): scores, intervals, token budgets and exact McNemar tests.
- [`scripts/export_omlx.py`](scripts/export_omlx.py): converts an oMLX export into the files above.

The questions, reference answers and raw model outputs are left out on purpose. They belong to the benchmark authors, and publishing them again would help them leak into training data.

Python 3 is enough, there is nothing to install:

```bash
python3 benchmarks/scripts/paired.py livecodebench 2026-12-2   # all runs with medium or high effort
python3 benchmarks/scripts/paired.py truthfulqa
```
