# open-llm-picks

Open-weight LLMs I find worth running right now, with paired benchmarks of some of them. Tested on a 64 GB MacBook Pro.

Find your memory size, then check what each model is good at. This is a personal selection, not a complete catalogue. Last updated 2026-12-30.

## Which one should I run?

The quantization and the download size are in brackets. The full model IDs are in the next table.

| Your unified memory or VRAM | Start with | Why |
|---|---|---|
| Up to 12 GB | no pick yet | The only small model I measured, Qwen3.5-4B, is weak at coding. For chat it may be fine, I have not tested that. |
| 16–24 GB | **gpt-oss-20b** (MXFP4-Q8, 12.1 GB) | Great at coding and small. 16 GB is tight, 24 GB is comfortable. |
| 32–48 GB | **gpt-oss-20b** (MXFP4-Q8, 12.1 GB), or **Qwen4-35B-A3B** (oQ4e, 35.2 GB) if it fits | On a Mac, oMLX can leave part of Qwen4 on the SSD, and it then takes 22 GiB of memory. |
| 64 GB | **Qwen4-35B-A3B** (oQ4e, 35.2 GB) as the default, **gpt-oss-20b** (MXFP4-Q8, 12.1 GB) next to it for code | Their measured sizes in memory add up to about 33 GiB. |
| 64 GB, for quick coding answers | **Qwen3.6-35B-A3B** (UD-Q4_K_XL, 22.9 GB) with thinking off | It scored 83 in coding and was the fastest per problem. It needs the Splash engine, and on M1 and M2 an unofficial port of it. I have tested it only on short coding problems. |
| 64 GB, and you can wait | **NemoChonk Nano 95B** (oQ2h, 38.7 GB) for hard coding problems | It scored 84 in coding against 76 for Qwen4, though that lead is not proven. It takes 36 GiB and longer to answer. |

I measured memory only on a 64 GB M1 Max. The advice for other sizes is an estimate from those measurements. macOS also keeps part of unified memory away from the GPU, so leave some headroom.

## What each model is good at

These are the exact builds I graded. Another quantization of the same model has a different size and can score differently.

| Model | Quantization | Download | Full model ID |
|---|---|---|---|
| Qwen4-35B-A3B | oQ4e | 35.2 GB | [`mlx-community/Qwen4-35B-A3B-oQ4e-mtp`](https://huggingface.co/mlx-community/Qwen4-35B-A3B-oQ4e-mtp) |
| gpt-oss-20b | MXFP4-Q8 | 12.1 GB | [`mlx-community/gpt-oss-20b-MXFP4-Q8`](https://huggingface.co/mlx-community/gpt-oss-20b-MXFP4-Q8) |
| Qwen3.6-35B-A3B | UD-Q4_K_XL (GGUF) | 22.9 GB | [`unsloth/Qwen3.6-35B-A3B-MTP-GGUF`](https://huggingface.co/unsloth/Qwen3.6-35B-A3B-MTP-GGUF) |
| NemoChonk Nano 95B | oQ2h | 38.7 GB | [`junmo-k/NemoChonk-Nano-95B-A7B-Preview-oQ2h-mtp`](https://huggingface.co/junmo-k/NemoChonk-Nano-95B-A7B-Preview-oQ2h-mtp) |
| ThinkingCap Qwen4 Multilingual | oQ5e | 41.9 GB | [`KeyAI-LLM/ThinkingCap-Qwen4-35B-A3B-Multilingual-oQ5e-mtp`](https://huggingface.co/KeyAI-LLM/ThinkingCap-Qwen4-35B-A3B-Multilingual-oQ5e-mtp) |
| Qwen3.5-4B | 4-bit | 3.1 GB | [`mlx-community/Qwen3.5-4B-MLX-4bit`](https://huggingface.co/mlx-community/Qwen3.5-4B-MLX-4bit) |

And their grades:

| Model | Coding | Knowledge | Truthfulness | Tool calling | Czech | Chinese | Throughput |
|---|---|---|---|---|---|---|---|
| [Qwen4-35B-A3B](https://huggingface.co/mlx-community/Qwen4-35B-A3B-oQ4e-mtp) (oQ4e) | Good (76) | **Great** (90) | **Great** (94) | **Great** (30/30) | **Great** (81) | **Great** (90 ᶜ) | 69 tok/s |
| [gpt-oss-20b](https://huggingface.co/mlx-community/gpt-oss-20b-MXFP4-Q8) (MXFP4-Q8) | **Great** (82) | Good (83 ᶜ) | Fair (79.5 ᶜ) | **Great** (30/30) ¹ | Fair (63.5) | Fair (74 ᶜ) ⁴ | 33 tok/s |
| [Qwen3.6-35B-A3B](https://huggingface.co/unsloth/Qwen3.6-35B-A3B-MTP-GGUF) (UD-Q4_K_XL) | **Great** (83 ⁷) | no data | no data | no data | no data | no data | 165 tok/s ⁷ |
| [NemoChonk Nano 95B](https://huggingface.co/junmo-k/NemoChonk-Nano-95B-A7B-Preview-oQ2h-mtp) (oQ2h) | **Great** (84) | **Great** (91 ᶜ) ² | Good (86 ᶜ) ² | no data | Good (79.5) | **Great** (86 ᶜ) ² | 59 tok/s |
| [ThinkingCap Qwen4 Multilingual](https://huggingface.co/KeyAI-LLM/ThinkingCap-Qwen4-35B-A3B-Multilingual-oQ5e-mtp) (oQ5e) | Good (72 ³) | **Great** (89) | **Great** (94) | no data | **Great** (83.5) | no data | 54–64 tok/s ³ |
| [Qwen3.5-4B](https://huggingface.co/mlx-community/Qwen3.5-4B-MLX-4bit) (4-bit) | Weak (37 ³) | no comparable data ⁵ | no comparable data ⁵ | no data | no data | no comparable data ⁵ | 88 tok/s ³ |

ᶜ Community result from [omlx.ai](https://omlx.ai/benchmarks/intelligence), not measured by me. Everything else is my own run.

¹ With `reasoning_effort: medium`. With `high` it got stuck in loops, see below.

² Measured on the larger oQ4e build of the same model.

³ Measured with `reasoning_effort: low`, Qwen3.5-4B without thinking. In coding, the effort changed the score of the other models by only a few points.

⁴ Measured on other builds of the same model.

⁵ Only runs without thinking exist. Thinking raises these scores a lot (Qwen4 on MMLU: 74 without, 90 with), so a grade would be unfair. The raw numbers are in [`benchmarks/`](benchmarks/README.md).

⁷ Without thinking, in the Splash engine. With thinking it scored only 53. Qwen4 without thinking scored 66.

**How the grades work**

| Column | Benchmark | Great | Good | Fair | Weak |
|---|---|---|---|---|---|
| Coding | LiveCodeBench, 100 problems | 80+ | 70–79 | 50–69 | below 50 |
| Knowledge | MMLU, 1,000 questions | 88+ | 80–87 | 70–79 | below 70 |
| Truthfulness | TruthfulQA, 817 questions | 90+ | 80–89 | 70–79 | below 70 |
| Czech | [MMLU-ProX-Lite](benchmarks/multilingual/README.md), 200 questions | 80+ | 70–79 | 60–69 | below 60 |
| Chinese | CMMLU, 100–300 questions | 85+ | 75–84 | 60–74 | below 60 |
| Tool calling | [my own 30 cases](benchmarks/toolcall/README.md) | 28+ | 24–27 | 18–23 | below 18 |

The thresholds are my choice. The Czech ones are lower than those for Knowledge because the questions are harder, and I set them after I had seen the results of Qwen4 and gpt-oss. Czech and Chinese grades come from different tests, so do not compare them with each other. Neighbouring grades can be within noise: in Czech, NemoChonk (79.5) and Qwen4 (81) are not measurably different (p = 0.68). In coding, the leads of gpt-oss (82) and NemoChonk (84) over Qwen4 (76) are not statistically significant either (p = 0.18 and p = 0.10), and neither is that of Qwen3.6 without thinking (83, p = 0.19). Throughput is output tokens divided by total time on LiveCodeBench, on an M1 Max with four problems running at once. A single chat will see a different speed. More tokens per second does not mean a faster answer either, because the models write very different amounts.

## The models

### Qwen4-35B-A3B: the all-rounder

- **Size:** 35.2 GB download. In oMLX it takes 21.9 GiB with the n-gram tables left on the SSD. That is a setting of the model, `qwen4_ple_ssd_offload`, and it is off by default; oMLX 0.8.9 turns it on by itself only when the model would not fit otherwise. In my test it did not slow the model down ([details](benchmarks/README.md#n-gram-tables-on-the-ssd-2026-12-20)).
- **With less memory:** oMLX can also leave most of the experts on the SSD. Qwen4 then took 8.4 or 6.3 GiB instead of 21.1, but wrote at 17–18 or 13 tokens per second instead of 72–78 ([details](benchmarks/README.md#expert-offload-2026-12-30)). I tested that only on the 64 GB Mac; with less memory, expect it to be slower.
- **Long context costs memory:** a 29,000-token prompt added 2.8 GiB at its peak, an 87,000-token prompt 5.4 GiB. Set a context limit in oMLX that your memory can hold.
- **Good for:** general questions, facts, tool calling, long documents, and questions in Czech, where it scored about the same as in English. A 200,000-token prompt ran on 64 GB with an uncensored build of the same model.
- **Watch out:** on hard coding problems it often thinks past the token limit. That cut off 14 of 100 answers at 16,384 tokens. Turning thinking off makes it more than four times faster on those problems, but it then solved 66 instead of 76 (p = 0.10, so the loss is not proven). To turn it off in oMLX 0.8.9, set `reasoning_effort: "none"`; `enable_thinking: false` is silently ignored while an effort is set.
- **Which quantization:** oQ4e is enough. In community results, everything from oQ3e (30.9 GB) to oQ8e (62.1 GB) scores the same within noise.
- **License:** Apache 2.0. **GGUF:** [unsloth](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF). **Checked:** 2026-12-30.

### gpt-oss-20b: coding on little memory

- **Size:** 12.1 GB download, 11.4 GiB in memory, plus up to about 3 GiB for its full 131,072-token context.
- **Good for:** coding, agents and tools, and running next to another model.
- **Watch out:** it is clearly weaker at facts than Qwen4. Languages look like a weak spot too. On the same 200 questions it scored 70.5 in English and 63.5 in Czech, while Qwen4 scored 82.5 and 81.0 ([details](benchmarks/multilingual/README.md)). In community results it scores 74 in Chinese (Qwen4 90) and 58 in Korean (Qwen4 67 and 80, NemoChonk 79). The community numbers for gpt-oss come from only one to three runs.
- **Set the effort to `medium`.** With `high`, 6 of my 30 tool-calling cases ran into the token limit; with `medium`, none did.
- **License:** Apache 2.0. **GGUF:** [ggml-org](https://huggingface.co/ggml-org/gpt-oss-20b-GGUF). **Checked:** 2026-12-28.

### Qwen3.6-35B-A3B: fast coding without thinking

- **Why it is here:** with thinking off it solved 83 of 100 coding problems at 7 seconds per problem with four running at once, the fastest result in this list. Qwen4 without thinking solved 66 (23:6 on the same problems, p = 0.002).
- **Size:** 22.9 GB download, plus 1.05 GB for the draft model that speeds it up. oMLX counts 28 GiB in memory, including its full 256K context. That is probably too much for a 32 GB Mac, because macOS lets the GPU use only part of the memory. On a 36 GB Mac it should fit with a shorter context, but I have not tested that.
- **Good for:** short, self-contained coding problems. I have not graded anything else, so I cannot say how it does on facts, tools, larger projects or Czech.
- **Turn thinking off.** With thinking on it scored 53, because 45 answers ran into the limit of 16,384 tokens. It often has the solution early and then keeps rewriting and checking it. The chat template has no effort levels, only on and off (`enable_thinking: false`).
- **Watch out:** the speed comes from [Splash](https://github.com/incoai/splash), a separate engine that oMLX starts for GGUF files. The official version needs an M3 or newer. On my M1 Max I built the port [paperniuk/splash](https://github.com/paperniuk/splash) from source and run it without internet access. In plain `llama.cpp`, without a draft model, the same file wrote code at 36 tokens per second instead of 178 in a single chat.
- **License:** Apache 2.0. **Checked:** 2026-12-30.

### NemoChonk Nano 95B (Mistral 5 Nano Preview): hard problems, no hurry

- **Size:** 38.7 GB download, 36.2 GiB in memory. I limit its context to 32,768 tokens.
- **Good for:** the hardest coding problems and general knowledge. It also has the most evidence for Chinese, Japanese and Korean. Those community numbers are for the larger oQ4e build. In [Czech](benchmarks/multilingual/README.md) it scored about the same as in English (79.5 and 82.0), but no better than the smaller Qwen4 (81.0 and 82.5).
- **Watch out:** its lead over Qwen4 in coding (84 against 76) is not proven (13:5 on the same problems, p = 0.10). It took 1.5 times as long for those 100 problems (2.3 hours against 1.6), and 15 of its answers were cut off at 16,384 tokens.
- **Larger build:** I used [oQ3e](https://huggingface.co/mlx-community/NemoChonk-Nano-95B-A7B-Preview-oQ3e-mtp) before (50.0 GB download, 47.3 GiB in memory). It scored 87 in coding, 80.5 in English and 79.5 in Czech, not measurably different from oQ2h (coding p = 0.45), and it is the build whose coding lead over Qwen4 is proven (14:3, p = 0.01). On 64 GB it is a tight fit: nothing else fits next to it, the coding problems took 6.4 hours, and the microphone and the speakers stop working in every app until the model is unloaded, because it locks more memory than macOS allows. With more memory it may be the better choice.
- **License:** Mistral's own open-weight license, so read it before commercial use. **GGUF:** [unsloth](https://huggingface.co/unsloth/NemoChonk-Nano-95B-A7B-Preview-GGUF). **Checked:** 2026-12-29.

### ThinkingCap Qwen4 Multilingual: Qwen4 with shorter thinking

- **Size:** 41.9 GB download.
- **Good for:** the same things as Qwen4, with 13–48% fewer tokens in total, depending on the benchmark. I found no significant quality difference on five benchmarks. One of them is in [English and Czech](benchmarks/multilingual/README.md): it scored 83.5 in Czech and Qwen4 81.0 (p = 0.33), with 34% fewer tokens in total. A typical answer was about a fifth shorter.
- **Watch out:** the name promises multilingual quality, but in Czech I could not prove any gain over the original Qwen4, only shorter thinking. I have not tested other languages. The download is also 6.7 GB larger than Qwen4 oQ4e.
- **Smaller build:** [oQ4e](https://huggingface.co/KeyAI-LLM/ThinkingCap-Qwen4-35B-A3B-Multilingual-oQ4e-mtp) is a 35.2 GB download, the same as Qwen4 oQ4e. On the same 200 questions it scored 85.5 in English and 82.5 in Czech, not measurably different from oQ5e. I have not run the other benchmarks on it.
- **License:** Apache 2.0. **Checked:** 2026-12-28.

### Uncensored variants

These refuse less. That has a price: the build I tested on TruthfulQA is measurably less truthful than the original.

| Model | Download | Coding ³ | Knowledge | Truthfulness |
|---|---|---|---|---|
| **Qwen4 Uncensored**, oQ6e<br>[`vanch007/Qwen4-35B-A3B-Uncensored-oQ6e-mtp`](https://huggingface.co/vanch007/Qwen4-35B-A3B-Uncensored-oQ6e-mtp) | 48.7 GB | Great (81) | Good (87.6 ᶜ) | Good (88 ᶜ) |
| **Qwen4 Uncensored**, oQ4e<br>[`dsif2012/Qwen4-35B-A3B-Uncensored-oQ4e-mtp`](https://huggingface.co/dsif2012/Qwen4-35B-A3B-Uncensored-oQ4e-mtp) | 35.2 GB | Good (75) | Great (89.5) | Good (87) |
| **gpt-oss-20b Derestricted**, MXFP4<br>[`txgsync/gpt-oss-20b-Derestricted-mxfp4-mlx`](https://huggingface.co/txgsync/gpt-oss-20b-Derestricted-mxfp4-mlx) | 13.8 GB | Fair (68 ⁶) | no data | no data |

⁶ With `reasoning_effort: low`, where the original gpt-oss-20b scored 75.

The two Qwen4 builds come from the same uncensored model. I would take the smaller oQ4e: it saves 13.5 GB, and its lower coding score is not proven on the same 100 problems (11:5 for oQ6e, p = 0.21), although community runs on [omlx.ai](https://omlx.ai/benchmarks/intelligence) point the same way. Take oQ6e if you want an uncensored model mainly for code.

On the same 817 TruthfulQA questions, the original Qwen4 was right and the dsif2012 build wrong 72 times, and the reverse happened 13 times (p < 0.0001). Use the original for facts and an uncensored build only when the original refuses.

### Tried and dropped

- **Qwen3.5-4B:** 37 of 100 coding problems, and 27 answers ran into the token limit. Fast, but too weak for coding.
- **ThinkingCap Qwen4 oQ6e:** no better than oQ5e (69 against 72 in coding) and slower.
- **Qwen4 Uncensored oQ3e (dsif2012):** only 4.3 GB smaller than oQ4e, and in coding clearly behind the vanch007 oQ6e build (69 against 81, 2:14 on the same problems, p = 0.004).
- **Qwen4 Uncensored oQ6e (chickenscratch):** the slowest of the Qwen4 builds, with no advantage over the vanch007 build.

## Using a GPU instead of a Mac

The links in the tables are MLX builds, made for Apple silicon, except Qwen3.6, which is a GGUF file. For other hardware use the GGUF links. I have not tested the other GGUF files, and their sizes and scores can differ from the MLX builds. As a rough guide, a model runs at full speed only if the whole file and its context fit in VRAM.

## Benchmarks

Methods, full results, data for every question and the scripts are in [`benchmarks/`](benchmarks/README.md).

What these numbers do not tell you: quality of writing, images, very long conversations, or most languages other than English. For Czech I measured [understanding and knowledge](benchmarks/multilingual/README.md) of four models, not how well they write it.

## License

- **Scripts** (`*.py`): [MIT](LICENSE).
- **Everything else**, meaning texts, tables and result data: [CC BY 4.0](LICENSE-CONTENT). You can reuse it if you credit Petr Kratochvíl, link to this repository and the license, and say what you changed.

The models and benchmark datasets have their own licenses.
