# AGENTS.md

Guidance for AI coding agents working in this repository.

## Project overview

A short, opinionated list of open-weight LLMs worth running on your own hardware, with paired benchmarks of some of them. `README.md` is the product: a reader picks a model by available memory and by task. `benchmarks/` holds the evidence. The repository is public and written in English.

## Run

Python 3 standard library only, nothing to install.

- Compare runs: `python3 benchmarks/scripts/paired.py livecodebench 2026-12-2` (all runs with thinking)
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
