# Data

Nothing in this directory is committed except the 100k manifest. Three scripts rebuild it, and every source is pinned to a
revision or a sha256:

```bash
python scripts/fetch_eval_sets.py     # the four official test sets, from their original releases
```

```bash
python scripts/prepare_data.py        # training and validation data, cleaned of anything that overlaps a test set
```

```bash
python scripts/build_eval_100k.py --audit results/data-audit-100k   # the 100,000-problem suite
```

| Use | Source | Rows | Licence |
|:--|:--|--:|:--|
| train | [`openai/gsm8k`](https://huggingface.co/datasets/openai/gsm8k), train | 7,473 | MIT |
| train | [`SevenAIGmbH/MATH-lighteval`](https://huggingface.co/datasets/SevenAIGmbH/MATH-lighteval) (formerly DigitalLearningGmbH), train | 7,500 | MIT |
| train | [`allenai/ai2_arc`](https://huggingface.co/datasets/allenai/ai2_arc), ARC-Challenge, train | 1,119 | CC BY-SA 4.0 |
| train | [LogiQA](https://github.com/lgw863/LogiQA-dataset), Train.txt | 7,376 | none stated |
| test | [GSM8K](https://github.com/openai/grade-school-math), test | 1,319 | MIT |
| test | [MATH-500](https://github.com/openai/prm800k/tree/main/prm800k/math_splits), test | 500 | MIT |
| test | ARC-Challenge, test, from AI2's ARC-V1-Feb2018 release | 1,172 | CC BY-SA 4.0 |
| test | [LogiQA](https://github.com/lgw863/LogiQA-dataset), Test.txt | 651 | none stated |

Because LogiQA states no licence, the problems themselves are never published here. Run directories under `results/` hold problem
ids, the gold answer, and what the model wrote.

Files in `data/processed/`:

| File | Contents |
|:--|:--|
| `eval_<benchmark>.jsonl` | the test sets, with `manifest_eval.json` |
| `eval_gsm8k_train.jsonl` and the other pools, `manifest_eval_100k.json` | the 100,000-problem suite (see below); the manifest is committed |
| `train.jsonl`, `val.jsonl` | 9,000 and 1,000 problems; `manifest.json` lists every dropped row |
| `eval_val.jsonl` | the validation problems for `scripts/select_checkpoint.py` |
| `sft_rft.jsonl`, `sft_rft_val.jsonl`, `grpo_prompts.jsonl` | what `scripts/sample_rft.py` makes for the two training arms |

## The 100,000-problem suite

`scripts/build_eval_100k.py` builds the suite the training-time measurement runs on: the four official test sets (de-duplicated,
so ARC keeps 1,170 and LogiQA 650) plus seven pools from the same benchmarks' own splits and MetaMathQA, filling the suite to
exactly 100,000 problems. Every pool is normalised, de-duplicated, decontaminated against the official test sets (exact problem
hash plus 13-word overlap, `qwen4lab.data.decontaminate`) and against the rest of the suite; the metalmath fill is a stratified
draw over its type field, so the suite keeps the shape of its source.

| Pool | Problems | Source (pinned revision) | Decontamination drops |
|:--|--:|:--|--:|
| gsm8k_train | 7,469 | `openai/gsm8k` train @ 740312a | 4 |
| math_train | 7,316 | `SevenAIGmbH/MATH-lighteval` train @ 0530c78 | 172 |
| math_rest | 500 | `SevenAIGmbH/MATH-lighteval` test @ 0530c78, the part MATH-500 does not cover | 588 |
| svamp | 1,000 | `ChilleD/SVAMP` train + test @ 5e0bf1e | 0 |
| mawps | 2,647 | `MU-NLPC/Calc-mawps` train + validation + test @ 38c1005 | 0 |
| aqua | 508 | `deepmind/aqua_rat` test + validation @ 33301c6 | 0 |
| metalmath | 76,921 | `meta-math/MetaMathQA` @ aa4f34d, stratified over type | 375 |

The audit of every pool (rows, duplicates, drops) is written to `results/data-audit-100k/summary.json`, and the counts and
sha256 of every file to `data/processed/manifest_eval_100k.json`, which is committed. `scripts/gpu_baseline.sh` measures the
whole suite on one H200 in both modes (`SETS="gsm8k math500 ..."` or the whole list) and downloads the suite from
[`fuchang33/qwen4-reasoning-lab-evals`](https://huggingface.co/datasets/fuchang33/qwen4-reasoning-lab-evals) when it is not
already in `data/processed/`.

One row: `id, source, category, difficulty, kind (math or choice), problem, choices, answer, solution, verified`. `verified`
means that the gold answer parses into a form a program can check. It does not mean that the label is right.
