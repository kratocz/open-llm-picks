# AGENTS.md

Guidance for AI coding agents working in this repository.

## Project overview

A short, opinionated list of open-weight LLMs worth running on your own hardware, with paired benchmarks of some of them. `README.md` is the product: a reader picks a model by available memory and by task. `benchmarks/` holds the evidence. The repository is public and written in English.

## Run

Python 3 standard library only, nothing to install.

- Compare runs: `python3 benchmarks/scripts/paired.py livecodebench 2026-12-2` (all runs with medium or high effort)
- Add runs from oMLX: `python3 benchmarks/scripts/export_omlx.py benchmarks/data <export.json> --date YYYY-MM-DD --effort high`
- Tool-calling test: see `benchmarks/toolcall/README.md`
- Same questions in several languages: `python3 benchmarks/multilingual/prox_bench.py run raw/prox.jsonl --langs en,cs <model>[@effort]`, then `report`. The run file holds model answers and stays in `raw/`; publish only the output of `export`.

## Rules for the content

- Every grade in `README.md` follows from a number and the published thresholds. No number means "no data", never a guess.
- Say where a number comes from: own measurement, community data (with the number of runs), or the model card.
- Compare models only on the same questions and with the same thinking mode. State when that is not the case.
- Differences need a paired test. Without p < 0.05, do not write that one model is better.
- Changing a row means updating its "checked" date. Keep the list short; a new model needs one sentence on why it is here.
- Models that were dropped stay listed with the reason.
- Token savings need the median next to the total. A few answers that ran to the token limit dominate the total, so also give it without the cut-off answers.
- Advice by memory size compares the model's size in memory, with its context, to what macOS lets the GPU use, not to the total RAM. That limit was 51.8 GiB on the 64 GB test machine (Metal `recommendedMaxWorkingSetSize`); for other sizes it is an estimate, so say so.

## Publishing a run made by oMLX

1. Check in the output that thinking was really on or off, not only that it was requested. For Qwen4, a prompt with thinking off is one token longer than with an effort set; Splash logs `thinking on` or `thinking off` for every request.
   - oMLX 0.8.9 overwrites the model's saved `enable_thinking` with the mode of the run ([issue 7281](https://github.com/jundot/omlx/issues/7281)), so note the settings before a run and restore them after it.
   - oMLX keeps the results only in memory: save the export before it restarts. It uploads every run of 100 or more questions to omlx.ai by itself, and a run unloads all other models, so nobody should be using them.
2. Export only the runs you want to add, with their `--date` and `--effort`. Use `off` without thinking and `on` for a model that thinks but has no effort levels.
3. oMLX names a GGUF model after its file. Before exporting, rename `model_id` to `org--repo:QUANT`, for example `unsloth--Qwen3.6-35B-A3B-MTP-GGUF:UD-Q4_K_XL`, and confirm that the tested file is the one in that repository.
4. Name the engine when it is not oMLX itself, because the times then compare a model together with its engine.
5. Update the tables and dates in `README.md` and `benchmarks/README.md`.

## Publishing a multilingual run

1. Check the log for `FAILED` and run the same command again until nothing is left to do.
2. Read the replies that did not end with the requested answer line. If the parser misses a clear answer, fix `extract()` for all models and say so in the README.
3. Export only models whose run is complete. `raw/prox.jsonl` also holds the rows of a run still in progress, so filter those out first.
4. Update the tables and the counts in all three READMEs (`README.md`, `benchmarks/README.md`, `benchmarks/multilingual/README.md`).

## Never commit

- Benchmark questions, reference answers, or raw model outputs from public benchmarks. Raw exports go to the ignored `raw/` directory.
- Rows downloaded from omlx.ai. Publish only medians with a link.
- Private addresses, host names, API keys, or usage logs.

## Conventions

- Prose is not hard-wrapped: one paragraph is one line.
- Commit messages follow Conventional Commits.
