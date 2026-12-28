# Tool-calling test

Thirty cases with twelve mock tools (weather, currency, flights, e-mail, calendar and so on). All tools are offered in every case. The script returns fixed tool results to the model and continues for up to eight turns at temperature 0. A checker then judges the recorded calls and the final answer. The prompts are in Czech, the tool definitions in English.

| Group | Cases | What it checks |
|---|---|---|
| single | 6 | one correct call |
| parallel | 4 | several independent calls |
| chain | 6 | the result of one call feeds the next |
| no_tool | 6 | answering without calling anything |
| missing_info | 3 | not acting when a required detail is missing |
| complex_args | 4 | arrays of objects, integers, booleans, enums |
| date | 1 | working out "tomorrow" from the current date |

## Results (2026-12-24)

| Model and effort | Passed | Tokens | Ran into the token limit |
|---|---|---|---|
| Qwen4-35B-A3B oQ4e, `high` | **30/30** | 5,716 | 0 |
| Qwen4-35B-A3B oQ4e, `xhigh` | **30/30** | 8,308 | 0 |
| gpt-oss-20b, `medium` | **30/30** | 8,167 | 0 |
| gpt-oss-20b, `high` | 26/30 | 66,277 | 6 |

- **gpt-oss-20b with `high` effort is a bad fit for tools.** Asked to make several calls, it can loop in its reasoning until the limit. One of its 26 passes was an empty answer to a case that needed no tool, so 25 is the fairer number.
- Every call from both models was valid JSON with all required arguments.
- **The test is too easy to rank the two models.** A perfect score means "handles ordinary tool use", not "equally good". It has no large tool sets, long chains or failing tools.
- I wrote down before the run that a gap of 4 cases would count only as a hint, and that proof needs p < 0.05. Qwen4 against gpt-oss with `high` has p = 0.125.

## Run it

It works with any OpenAI-compatible server.

```bash
BASE_URL=http://127.0.0.1:8111/v1 python3 benchmarks/toolcall/toolcall_bench.py results.jsonl my-model my-model@medium
```

The optional `@effort` is sent as `reasoning_effort` in `chat_template_kwargs`, which your server has to support. Set `API_KEY` if the server needs one.

In [`results-2026-12-24.jsonl`](results-2026-12-24.jsonl), `qwen` and `gpt` are the two models above with their default effort, which was `high` that day. `qwen@high` is a repeat of `qwen` and gave the same token counts. Names and addresses in the cases are made up.
