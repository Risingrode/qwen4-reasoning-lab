<div align="center">

<img src="assets/banner.svg" width="100%" alt="Qwen4 Reasoning Lab: fine-tuning Qwen4-35B-A3B with verifiable rewards, measured with paired statistics and an audited grader">

[![grader audit](https://img.shields.io/badge/grader%20audit-44%2C986%20of%2044%2C986-2ea44f)](results/verifier-audit/RESULTS.md)
[![test-set overlap](https://img.shields.io/badge/test--set%20overlap-206%20rows%20removed-2ea44f)](results/data-audit/summary.json)
[![GRPO round 1](https://img.shields.io/badge/GRPO%20round%201-%2B3.3%20pp%2C%20%E2%88%9237%25%20tokens-e85a17)](results/trained-gpu/RESULTS.md)
[![model](https://img.shields.io/badge/model-Qwen4--35B--A3B-7c3aed)](https://huggingface.co/Qwen/Qwen4-35B-A3B)
[![license](https://img.shields.io/badge/license-Apache--2.0-0969da)](LICENSE)
[![Hugging Face](https://img.shields.io/badge/%F0%9F%A4%97%20Hugging%20Face-model%20%26%20evals-ffcc4d)](https://huggingface.co/collections/fuchang33/qwen4-reasoning-lab-6b2ce522b6c4721f06d46955)

**[Quickstart](#quickstart)** &nbsp;·&nbsp; **[Artifacts](#artifacts-and-status)** &nbsp;·&nbsp; **[Design](#experimental-design)** &nbsp;·&nbsp; **[Audits](#pre-training-audits)** &nbsp;·&nbsp; **[Evaluation](#evaluation)** &nbsp;·&nbsp; **[Compute log](#compute-log)** &nbsp;·&nbsp; **[Recipe](#training-recipe)** &nbsp;·&nbsp; **[Budget](#plan--budget)** &nbsp;·&nbsp; **[Limitations](#limitations--known-issues)**

English · [简体中文](README.zh-CN.md)

</div>

<!-- status:start -->
> [!NOTE]
> **Status.** The untouched model is scored on all 3,642 problems, thinking and direct, on one NVIDIA H200 (2026-12-28). The GRPO-trained adapter is scored on all 100,000 problems of the measurement suite, direct mode, on one NVIDIA H200 (2026-12-27). Training bought +3.3 points of accuracy over the four official sets and 37% shorter answers. The next stage needs more compute.
<!-- status:end -->

[Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B) can think before it answers, or answer directly.

**How much does thinking improve accuracy? Can a reward that a program checks automatically train that ability into direct answers?**

**What this is.** A measurement-and-training lab for that one question. The gap between the two modes is measured on four official benchmarks and on a decontaminated 100,000-problem suite; two LoRA adapters are trained to close it — SFT on the model's own verified answers, async GRPO on a right-or-wrong reward — and everything is compared against the untouched base model with paired statistics. The GRPO adapter is trained and released: one round of async GRPO on a single H200, scored on all 100,000 problems of the suite.

**Why it matters.** Thinking is worth +6.0 points of accuracy — and 556 tokens per answer instead of 427. The trained adapter gives most of that accuracy back to the direct mode: +3.3 points over the same problems, with answers 37% shorter than the untouched direct mode (268 tokens on average). Direct answers are what most deployments serve — no reasoning parser, no thinking budget to manage — so a trained direct model is cheaper to serve and faster to use, for every downstream caller.

**What it is for.** Three things compound. The model: a direct-answer model that keeps most of thinking's accuracy. The recipe: verifiable rewards, a decontaminated 100,000-problem suite, and paired tests — a fine-tuning pipeline that transfers to any model whose two modes disagree. The evidence: every number is recomputed from public answers, so the next round of training can be checked the same way. The next stage — the SFT arm, a second GRPO round, and the final three-model comparison — needs the compute in [Plan & budget](#plan--budget).

Fine-tuning results are easy to get wrong: test questions leak into training data, the grader marks correct answers wrong, or the claimed gain is just noise. All three are measured here first.

| 100,000 | 44,986 | 206 | +6.0 pp | +3.3 pp | −37% |
|:-:|:-:|:-:|:-:|:-:|:-:|
| <sub>evaluation-suite problems across eleven sets</sub> | <sub>answers with known correct verdicts, all graded correctly</sub> | <sub>training rows removed for overlapping with test sets</sub> | <sub>thinking gain over all 3,642 test problems</sub>[^flips] | <sub>trained-model gain over the same problems</sub>[^trained] | <sub>shorter answers, same accuracy</sub>[^trained] |

### Results at a glance

| Answer mode | Accuracy | Mean tokens | Answer speed |
|:--|--:|--:|--:|
| Thinking before answering | **94.6%** | 556 | baseline |
| Direct, untouched model | 88.6% | 427 | — |
| **Direct, GRPO-trained model** | **91.9%**[^glance] | **268** | **about 37% faster than the untouched direct mode** |

The trained model gives back more than half of thinking's accuracy, with answers a third shorter. No reasoning parser, no thinking budget to manage — and this is the mode every downstream caller serves.

## Quickstart

**Check the published numbers yourself**, in a few minutes. This downloads the official test sets, then regrades every
published answer and recomputes every number:

```bash
git clone <this repository> && cd qwen4-reasoning-lab
pip install -e ".[test]"
python scripts/fetch_eval_sets.py
python scripts/verify_run.py results/baseline-gpu --data-dir data/processed
```

**The rest, also quick:** run the tests, download the evaluation sets, and audit the grader. Each takes a few minutes.

```bash
pip install -e ".[test]" && pytest
```

```bash
python scripts/fetch_eval_sets.py && python scripts/audit_verifier.py
```

**One-click baseline on Lium.** Create an API key at [lium.io/api-keys](https://lium.io/api-keys), store it as the repository secret `LIUM_API_KEY`, then click **Actions → GPU baseline on Lium → Run workflow**. It rents one H100, spends at most \$10, commits the results, and always deletes the machine.

**Baseline on any GPU with 80 GB of memory:**

```bash
bash scripts/gpu_baseline.sh
```

**Baseline on Modal** (keeps running after the machine that started it disconnects; use `status` and `fetch` to retrieve results):

```bash
pip install modal==1.7.1 && modal deploy scripts/modal_baseline.py && python scripts/modal_baseline.py start
```

**Baseline through a hosted API:** [docs/baseline_api.md](docs/baseline_api.md)

### Artifacts and status

| Artifact | Type | Status |
|:--|:--|:--|
| [Grader audit](results/verifier-audit/RESULTS.md) | 44,986 answers with a known verdict | Released |
| [Training-data audit](results/data-audit/summary.json) | 23,468 rows checked against the test sets | Released |
| [A100 run, thinking](results/gpu-a100-limit50/RESULTS.md) and [direct](results/gpu-a100-limit50-nothink/RESULTS.md) | every answer with its score | Released |
| [Evaluation dataset](https://huggingface.co/datasets/fuchang33/qwen4-reasoning-lab-evals) | the same answers, browsable on Hugging Face | Released |
| [GRPO loop check](results/grpo-loop/README.md) | Qwen3-0.6B on two-digit additions | Released |
| Addition adapters: [0.6B](https://huggingface.co/fuchang33/Qwen3-0.6B-GRPO-Addition-LoRA), [1.7B](https://huggingface.co/fuchang33/Qwen3-1.7B-GRPO-Addition-LoRA), [4B](https://huggingface.co/fuchang33/Qwen3-4B-GRPO-Addition-LoRA) | Qwen3 LoRAs from the loop check at three sizes, on Hugging Face | Released |
| [Baseline, thinking](results/baseline-gpu/RESULTS.md) and [direct](results/baseline-gpu-nothink/RESULTS.md) | every answer with its score, all 3,642 problems | Released |
| [100,000-problem evaluation suite](data/processed/manifest_eval_100k.json) | eleven sets, decontaminated, built by `scripts/build_eval_100k.py` | Released |
| [GRPO adapter](https://huggingface.co/fuchang33/qwen4-reasoning-lab-grpo-lora-r16) | LoRA r16 for Qwen4-35B-A3B, trained by async GRPO, checkpoint-280 | Released |
| [Trained model, all 100,000 problems](results/trained-gpu/RESULTS.md) | every answer with its score, direct mode, one H200 | Released |
| SFT adapter | LoRA for Qwen4-35B-A3B, on [Hugging Face](https://huggingface.co/fuchang33/qwen4-reasoning-lab) | Planned (Gate 2) |
| Async GRPO adapter, round 2 | LoRA for Qwen4-35B-A3B, on [Hugging Face](https://huggingface.co/fuchang33/qwen4-reasoning-lab) | Planned (Gate 3) |

## Experimental design

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/figures/method-dark.svg">
  <img src="assets/figures/method-light.svg" width="100%" alt="Four steps. 1, cleaning: remove official training problems that duplicate test problems; 9,000 for training, 1,000 for validation. 2, sampling: the base model answers each problem 4 times, and a program checks every answer. 3, two adapters: SFT learns from correct answers; async GRPO gives 1 point for a correct answer and 0 for a wrong one, with 8 answers per problem. 4, comparison: pick checkpoints on validation, then compare each of the 3,642 test problems against the base model.">
</picture>
</p>

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/figures/decision-en-dark.svg">
  <img src="assets/figures/decision-en-light.svg" width="100%" alt="Decision rule. If thinking beats direct answers by at least 3 points at baseline, train direct answers to catch up. If the gap is smaller and thinking still has room to improve, train thinking mode. If accuracy has no room left, change the target to length: the same accuracy with fewer tokens.">
</picture>
</p>

* **The baseline decides what to train.** If thinking is at least 3 points ahead, train direct answers to catch up. If the gap is smaller and thinking still has room to improve, train thinking mode. If accuracy has no room left, the target becomes length: the same accuracy with fewer tokens. [Research plan](docs/research_plan.md)
* **SFT** uses only the model's own answers, and only those the grader marks correct. When training direct answers, the thinking is removed and only the final answer is kept.
* **GRPO** uses only problems the model sometimes gets right and sometimes gets wrong. If all 8 answers score the same, there is nothing to learn.
* **No LLM judge.** Answers are compared as numbers, math expressions ([math-verify](https://github.com/huggingface/Math-Verify)), or option letters. Only the last `\boxed{}` after the thinking ends counts.
* **Accuracy is always reported together with answer length,** because writing longer is the easiest way to inflate a score.

## Pre-training audits

### Grader

[`audit_verifier.py`](scripts/audit_verifier.py) generates answers with known verdicts for all 3,642 test problems:

- **Correct forms:** the formats models commonly write, such as `1,234`, `18.0`, `\dfrac`, `(B)`, and `b`.
- **Plausible wrong answers:** the last digit changed, the wrong base, two options written at once, or the correct answer appearing only in the thinking.

All 44,986 answers are now graded correctly. [Full audit](results/verifier-audit/RESULTS.md)

### Training data

A training row is removed if it duplicates a test problem or shares 13 consecutive words with one.

| Official training set | Rows | Same as a test problem | 13 consecutive words shared | Remaining after cleaning |
|:--|--:|--:|--:|--:|
| GSM8K | 7,473 | 0 | 4 | 7,469 |
| MATH | 7,500 | 1 | 171 | 7,316 |
| ARC-Challenge | 1,119 | 6 | 3 | 1,109 |
| LogiQA | 7,376 | 0 | 21 | 7,327 |

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/figures/cleaning-en-dark.svg">
  <img src="assets/figures/cleaning-en-light.svg" width="100%" alt="Training rows before and after cleaning for four official training sets. GSM8K loses 4 rows, MATH 184, ARC-Challenge 10, and LogiQA 49.">
</picture>
</p>

From what remains, 9,000 training problems and 1,000 validation problems are sampled. [Statistics and removed rows](results/data-audit/summary.json)

### How small a difference can the tests detect?

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/figures/resolution-dark.svg">
  <img src="assets/figures/resolution-light.svg" width="100%" alt="Smallest detectable gain as a function of the share of problems whose verdict flips between two models. At an 8% flip rate: 1.3 points for the four sets combined, GSM8K 2.2, ARC-Challenge 2.4, LogiQA 3.2, MATH-500 3.7.">
</picture>
</p>

A single benchmark cannot detect a gain of one or two points. So the main result is one pre-specified test over the four sets combined. Per-set results are reported too, with multiple-comparison correction for looking at four results. [Statistics](docs/statistics.md)

The four sets resolve a 1.3-point gain at an 8% flip rate; the 100,000-problem suite resolves 0.3. The trained model's +3.3-point gain is two and a half times the four-set resolution and more than ten times the suite's — it is a difference these tests can see, not one they have to take on faith.

### Training code

Real TRL training steps on a small, randomly initialized Qwen4 found problems that would have wasted a rented GPU
([details](docs/gate0_smoke_test.md)). All are fixed and checked again at every start:

- With Qwen's own tokenizer, a response cut off mid-thinking that had already guessed an answer **could still get full marks**.
- The training data contained two `<think>` tags.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/figures/grpo-gpu-dark.svg">
  <img src="assets/figures/grpo-gpu-light.svg" width="100%" alt="Accuracy and mean answer length after each of 8 training updates, one small panel per random seed. Accuracy rose in every run: from 24–28% before training to 86–97% after 8 updates, and answers shrank from 47 tokens to 34–42.">
</picture>
</p>

The full GRPO training loop has run end to end: TRL's async trainer, this repository's reward function, and a new adapter sent to the inference server after every update. The task is adding two numbers within 48 tokens. Across three runs, Qwen3-0.6B's accuracy **rose from 24–28% before training to 86–97% after 8 updates**. This shows the training code works; it does not show Qwen4's results.

[All runs](results/grpo-loop/README.md), including the earliest ones. Those stalled once the model had learned and there was nothing left to learn; training now ends automatically in that case.

The adapter from one more run is [on Hugging Face](https://huggingface.co/fuchang33/Qwen3-0.6B-GRPO-Addition-LoRA). On 500 additions it was not trained on, it answers all of them right within 48 tokens, against 22.8% for the untouched Qwen3-0.6B, mostly by writing shorter answers. The same recipe then ran on larger Qwen3 models. They explain more before answering, so each got a longer limit: [Qwen3-1.7B](https://huggingface.co/fuchang33/Qwen3-1.7B-GRPO-Addition-LoRA) goes from 37.2% to 85.6% right within 96 tokens, and [Qwen3-4B](https://huggingface.co/fuchang33/Qwen3-4B-GRPO-Addition-LoRA) from 33.6% to 98.4% within 160.

## Evaluation

Every answer can also be browsed problem by problem on Hugging Face: [qwen4-reasoning-lab-evals](https://huggingface.co/datasets/fuchang33/qwen4-reasoning-lab-evals).

### The 100,000-problem suite

Training-time measurement runs on 100,000 problems, not on the four official test sets alone: the four sets resolve a
1.3-point gain, fine for a question about thinking, but not for a trained model whose gain is expected to be smaller — the
suite resolves 0.3. Eleven sets, every source pinned to a
revision, every pool decontaminated against the official test sets (exact problem hash plus 13-word overlap) and against the rest
of the suite. `python3 scripts/build_eval_100k.py` rebuilds it; [`manifest_eval_100k.json`](data/processed/manifest_eval_100k.json)
records the counts and sha256 of every file, and the audit of every pool is in [`results/data-audit-100k/`](results/data-audit-100k/summary.json).

| Set | Problems | Source |
|:--|--:|:--|
| gsm8k | 1,319 | official GSM8K test |
| math500 | 500 | official MATH-500 test |
| arc_challenge | 1,170 | official ARC-Challenge test, 2 repeated problems removed |
| logiqa | 650 | official LogiQA test, 1 repeated problem removed |
| gsm8k_train | 7,469 | GSM8K train, decontaminated |
| math_train | 7,316 | MATH-lighteval train, decontaminated |
| math_rest | 500 | MATH-lighteval test, the part MATH-500 does not cover |
| svamp | 1,000 | SVAMP train + test |
| mawps | 2,647 | Calc-mawps train + validation + test |
| aqua | 508 | AQuA-RAT test + validation |
| metalmath | 76,921 | MetaMathQA, stratified over its type field, filling the suite to exactly 100,000 |

`gpu_baseline.sh` measures the whole suite on one H200 in both modes (stage 0-1 of the budget below); `scripts/evaluate.py --sets`
and `scripts/verify_run.py --sets` take any subset of the set names.

<!-- results:start -->
### Baseline on all 3,642 problems

| Benchmark | Problems | Thinking | 95% CI | Tokens | Direct | 95% CI | Tokens |
|:--|--:|--:|:-:|--:|--:|:-:|--:|
| GSM8K | 1,319 | **95.0%** | 93.7 - 96.0 | 328 | **88.5%** | 86.6 - 90.1 | 272 |
| MATH-500 | 500 | **91.0%** | 88.2 - 93.2 | 1,029 | **84.0%** | 80.5 - 87.0 | 628 |
| ARC-Challenge | 1,172 | **98.3%** | 97.4 - 98.9 | 268 | **94.0%** | 92.5 - 95.2 | 176 |
| LogiQA | 651 | **90.0%** | 87.5 - 92.1 | 1,173 | **82.6%** | 79.5 - 85.4 | 1,040 |

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="results/baseline-gpu/accuracy_by_tokens-dark.svg">
  <img src="results/baseline-gpu/accuracy_by_tokens-light.svg" width="100%" alt="Share of problems answered correctly within a token budget, per benchmark, thinking and direct">
</picture>
</p>

**What thinking buys:** +6.0 points over all 3,642 problems (95% CI +4.8 to +7.2, exact McNemar p < 0.001).

Base model, one sample per problem, max 16,384 completion tokens, run 2026-12-28. Thinking: reasoning effort `high`, temperature 1.0, top-p 0.95, top-k 20. Direct: effort `off`, temperature 0.7, top-p 0.8, top-k 20.

Hardware: 1x NVIDIA H200 (driver 580.65.06); checkpoint `qwen4-35b-a3b-uncensored`; llama.cpp `llama-server` (built from source), no reasoning parser, KV cache: -ctk q8_0 -ctv q8_0 (quantized KV cache); evaluation wall time 2h35m, 217 completion tokens/s; platform: local workstation, gpu=H200.

Every output with its score: [`results/baseline-gpu/`](results/baseline-gpu/) · full table: [`RESULTS.md`](results/baseline-gpu/RESULTS.md) · direct: [`results/baseline-gpu-nothink/`](results/baseline-gpu-nothink/)

The first run of this pipeline on the real model used a 2-bit build on one GPU: [`results/gpu-smoke/`](results/gpu-smoke/)

### Trained model on all 100,000 problems

| Benchmark | Problems | Accuracy | 95% CI | Format OK | Hit token limit | Mean tokens |
|:--|--:|--:|:-:|--:|--:|--:|
| GSM8K | 1,319 | **92.4%** | 90.9 - 93.7 | 100.0% | 0.0% | 175 |
| MATH-500 | 500 | **87.6%** | 84.4 - 90.2 | 100.0% | 0.0% | 400 |
| ARC-Challenge | 1,170 | **95.8%** | 94.5 - 96.8 | 100.0% | 0.0% | 111 |
| LogiQA | 650 | **87.1%** | 84.3 - 89.4 | 100.0% | 0.0% | 640 |
| MATH-rest | 500 | **86.0%** | 82.7 - 88.8 | 100.0% | 0.0% | 436 |
| SVAMP | 1,000 | **93.0%** | 91.2 - 94.4 | 100.0% | 0.0% | 150 |
| MAWPS | 2,647 | **91.5%** | 90.4 - 92.5 | 100.0% | 0.0% | 190 |
| AQuA-RAT | 508 | **83.1%** | 79.6 - 86.1 | 100.0% | 0.0% | 131 |
| MetaMathQA | 76,921 | **91.0%** | 90.8 - 91.2 | 100.0% | 0.0% | 220 |
| GSM8K train | 7,469 | **92.0%** | 91.4 - 92.6 | 100.0% | 0.0% | 171 |
| MATH train | 7,316 | **85.5%** | 84.7 - 86.3 | 100.0% | 0.0% | 421 |

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="results/trained-gpu/accuracy_by_tokens-dark.svg">
  <img src="results/trained-gpu/accuracy_by_tokens-light.svg" width="100%" alt="Share of problems answered correctly within a token budget, per benchmark, trained model, direct answers">
</picture>
</p>

**What training bought:** +3.3 points over the 3,639 problems of the four official sets (95% CI +1.9 to +4.6, exact McNemar p < 0.001): 54% of the +6.0-point thinking gap, in direct answers alone. Answers got 37% shorter on the same problems (427 to 268 tokens on average), so the trained model also answers about 37% faster.

GRPO adapter [`fuchang33/qwen4-reasoning-lab-grpo-lora-r16`](https://huggingface.co/fuchang33/qwen4-reasoning-lab-grpo-lora-r16), LoRA r16, checkpoint-280, merged into the weights before serving. One sample per problem, temperature 0.7, top-p 0.8, top-k 20, max 16,384 completion tokens, reasoning effort `off`, run 2026-12-27.

Hardware: 1x NVIDIA H200 (driver 580.65.06); checkpoint `fuchang33/qwen4-reasoning-lab-grpo-lora-r16 merged, served as qwen4-35b-a3b-grpo-direct`; vLLM 0.1.dev26393+gf247de72b, reasoning parser `qwen4`, KV cache: vLLM default (model dtype); evaluation wall time 6h31m, 1,011 completion tokens/s; platform: local workstation, gpu=H200.

Every output with its score: [`results/trained-gpu/`](results/trained-gpu/) · full table: [`RESULTS.md`](results/trained-gpu/RESULTS.md) · paired comparison: [`COMPARE.md`](results/trained-gpu/COMPARE.md)
<!-- results:end -->

### Output speed and cost by GPU

<p>
<picture>
  <img src="assets/gpu.png" width="100%" alt="Output tokens per second (left) and USD cost per million output tokens at GPU list price (right) for each GPU. B300 and B200 reach about 10,000 tokens/s, A100-80GB about 1,060, and L4 is slowest at about 344.">
</picture>
</p>

<!-- gpu:start -->
| GPU | Memory (peak / total) | Model load | Generation | Output speed (tokens/s) | vs A100-80GB | USD per 1M output tokens (list price) |
|:--|:-:|--:|--:|--:|--:|--:|
| B300 SXM6 AC | 266.5 / 269 GiB | 96 s | 9.5 s | **10,045** | 9.5× | $0.25 |
| B200 | 177.3 / 179 GiB | 78 s | 9.5 s | **10,020** | 9.5× | $0.21 |
| H100 80GB HBM3 | 78.3 / 80 GiB | 81 s | 21.6 s | **4,437** | 4.2× | $0.27 |
| H200 | 139.0 / 140 GiB | 85 s | 22.2 s | **4,321** | 4.1× | $0.32 |
| RTX PRO 6000 | 94.1 / 96 GiB | 107 s | 51.5 s | **1,864** | 1.8× | $0.51 |
| A100-SXM4-80GB | 78.2 / 80 GiB | 78 s | 90.7 s | **1,060** | 1.0× | $0.70 |
| A100-SXM4-40GB | 38.3 / 40 GiB | 107 s | 95.9 s | **996** | 0.9× | $0.61 |
| L40S | 43.3 / 45 GiB | 84 s | 104.1 s | **931** | 0.9× | $0.59 |
| A10 | 20.9 / 22 GiB | 90 s | 222.4 s | **432** | 0.4× | $0.64 |
| L4 | 20.9 / 22 GiB | 148 s | 281.8 s | **344** | 0.3× | $0.60 |

> Cost uses GPU list prices, without discounts or spot pricing. Speed ratios are relative to A100-SXM4-80GB at 1,060 tokens/s = 1.0×.
<!-- gpu:end -->

> **Read this table with care.** The model, the settings and the raw logs of this comparison are not in the repository yet, so it cannot
> be recomputed like the results above. Cards with less than 60 GB cannot hold the FP8 checkpoint of Qwen4-35B-A3B (60.2 GB), so the
> table does not show that model on every card.

## Compute log

<!-- HOW TO FILL THIS IN: replace each TBD with a measured number, never an estimate. Leave TBD where nothing was measured.
     Accuracy, 95% CI, tokens: RESULTS.md in results/baseline-gpu/ and results/baseline-gpu-nothink/.
     Overall gain, its interval and p: results/baseline-gpu/THINKING_GAIN.md.
     GPU, vLLM, wall time, speed: environment.json (gpus, packages.vllm, eval_wall_seconds, completion_tokens_per_second).
     GPU-hours and cost: the provider's bill, including setup and model download.
     Keep README.md and README.zh-CN.md the same. -->

Filled in by hand after each GPU run. `TBD` means **not measured yet**.

### Full baseline: all 3,642 problems

| Benchmark | Problems | Thinking | 95% CI | Tokens | Direct | 95% CI | Tokens |
|:--|--:|--:|:-:|--:|--:|:-:|--:|
| GSM8K | 1,319 | **95.0%** | 93.7 - 96.0 | 328 | **88.5%** | 86.6 - 90.1 | 272 |
| MATH-500 | 500 | **91.0%** | 88.2 - 93.2 | 1,029 | **84.0%** | 80.5 - 87.0 | 628 |
| ARC-Challenge | 1,172 | **98.3%** | 97.4 - 98.9 | 268 | **94.0%** | 92.5 - 95.2 | 176 |
| LogiQA | 651 | **90.0%** | 87.5 - 92.1 | 1,173 | **82.6%** | 79.5 - 85.4 | 1,040 |
| **All four** | **3,642** | **94.6%** | – | – | **88.6%** | – | – |

**Gain from thinking, all problems:** +6.0 points (95% CI +4.8 to +7.2, p < 0.001).

### How the baseline was run

| | Thinking | Direct |
|:--|:--|:--|
| Date (UTC) | 2026-12-28 | 2026-12-28 |
| Provider and GPU | Local workstation, 1x NVIDIA H200 | Local workstation, 1x NVIDIA H200 |
| Checkpoint | `qwen4-35b-a3b-uncensored` (GGUF IQ2_XS) | `qwen4-35b-a3b-uncensored` (GGUF IQ2_XS) |
| vLLM version | n/a -- llama.cpp server | n/a -- llama.cpp server |
| Evaluation wall time | 2h35m | 2h04m |
| Output speed (tokens/s) | 217 | 209 |
| Billed GPU-hours | 2.6 | 2.1 |
| Cost (USD) | own hardware | own hardware |
| Passed `verify_run.py` without `--allow-partial` | yes | yes |
| Raw answers | `results/baseline-gpu/` | `results/baseline-gpu-nothink/` |

### How the trained model was run

| | Trained model, direct |
|:--|:--|
| Date (UTC) | 2026-12-27 → 2026-12-28 |
| Provider and GPU | Local workstation, 1x NVIDIA H200 |
| Checkpoint | `fuchang33/qwen4-reasoning-lab-grpo-lora-r16` (LoRA r16, checkpoint-280, merged into the weights) |
| vLLM version | 0.1.dev26393 |
| Evaluation wall time | 6h31m |
| Output speed (tokens/s) | 1,011 |
| Completion tokens | 23,214,195 |
| Billed GPU-hours | 6.5 |
| Cost (USD) | own hardware |
| Passed `verify_run.py` without `--allow-partial` | yes |
| Raw answers | `results/trained-gpu/` |

### GPU-hours: planned and used

| Stage | GPU | Planned GPU-hours | Used | Cost (USD) | Passed its check? | Evidence |
|:--|:--|--:|--:|--:|:-:|:--|
| 0-1. Baseline on H200 | 1x H200 | 15 | 6.5 | own hardware | yes | the trained model's direct pass over all 100,000 problems, `results/trained-gpu/` |
| 1. Baseline, both modes | 1x H200 | not in the request | 4.7 | own hardware | yes | `results/baseline-gpu/`, all 3,642 problems |
| 2. Sampling and SFT | 1x H200 | 22 | TBD | TBD | TBD | TBD |
| 3. Async GRPO | 2x H200 | 43 | TBD | TBD | TBD | TBD |
| 4. Comparison | 1x H200 | 61 | TBD | TBD | TBD | TBD |
| Reserve, 25% | | 35 | TBD | TBD | – | TBD |
| **Total, stages 0-1 to 4 and reserve** | | **176** | TBD | TBD | | |

## Training recipe

Settings from [`configs/sft.yaml`](configs/sft.yaml) and [`configs/grpo.yaml`](configs/grpo.yaml). The GRPO arm has run once: one round of async GRPO, 280 updates on one H200, adapter [`fuchang33/qwen4-reasoning-lab-grpo-lora-r16`](https://huggingface.co/fuchang33/qwen4-reasoning-lab-grpo-lora-r16), released and scored on all 100,000 problems ([`results/trained-gpu/`](results/trained-gpu/)). SFT has not started; GRPO round 2 uses the compute requested below.

| | SFT | Async GRPO |
|:--|:--|:--|
| Learns from | the model's own answers that the grader accepted | reward 1.0 for a right answer, plus 0.1 for the format |
| Problems | those the trained mode does not always solve | those it solves only sometimes, 8 answers each |
| LoRA | rank 16, alpha 32, dropout 0.05 | rank 16, alpha 32, no dropout |
| Adapted layers | attention, linear attention, shared expert | the same |
| Learning rate | 5e-5, cosine | 1e-5 |
| Length | 1 epoch, up to 8,192 tokens per row | up to 300 updates, up to 4,096 tokens per answer |
| Hardware | 1x H200 | 2x H200: one generates, one trains |

<details>
<summary><b>Training (two H200s)</b></summary>
<br>

```bash
python scripts/prepare_data.py                                        # training and validation problems
scripts/serve_vllm_eval.sh &                                          # the untouched model
python scripts/sample_rft.py --model Qwen/Qwen4-35B-A3B --train-mode off
python scripts/train_sft.py
scripts/serve_vllm_grpo.sh & python scripts/train_grpo.py --train-mode off
python scripts/select_checkpoint.py outputs/grpo --reasoning-effort off   # on validation, with the adapters served
python scripts/evaluate.py --model <base model or chosen checkpoint> --reasoning-effort off --n-samples 8 --out results/<base or grpo>
python scripts/compare_results.py --base results/base --tuned results/grpo
```

Start with the [two-GPU check](docs/gate0_smoke_test.md).
</details>

## Plan & budget

Roughly **176 H200 GPU-hours** are needed (about \$655 to \$1,011 at Lium prices). If any stage fails its check, stop spending.

**What is done, and what the compute buys.** Stage 0-1 and GRPO round 1 are done on one H200: the baseline covers all 3,642 problems in both modes, and the trained adapter covers all 100,000 problems in direct mode (+3.3 points, 37% shorter answers). What remains is the expensive part — the SFT arm, a second GRPO round, and the final three-model comparison on the 100,000-problem suite. That is what the hours below buy.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/figures/budget-en-dark.svg">
  <img src="assets/figures/budget-en-light.svg" width="100%" alt="H200 GPU-hour allocation, 176 hours in total: baseline 15 hours, sampling and SFT 22 hours, async GRPO 43 hours, comparison 61 hours, reserve 35 hours.">
</picture>
</p>

| Stage | Pass condition | H200 hours |
|:--|:--|--:|
| **0-1. Baseline** | All 100,000 problems evaluated in both modes, every number recomputed from raw answers | 15 |
| **2. Sampling and SFT** | The selected checkpoint is no worse than the base model on validation | 22 |
| **3. Async GRPO** | Reward rises, and the rise holds on validation | 43 |
| **4. Comparison** | Three models, one answer per problem on the 100,000-problem suite; public report, adapters, and all answers | 61 |
| Reserve, 25% | | 35 |

[How the hours were calculated](docs/compute_budget.md)

## Limitations & known issues

1. **One round of training.** The released GRPO adapter is round 1: 280 updates, 54% of the thinking gap recovered, answers 37% shorter. The SFT arm and a longer GRPO round need the compute requested below; until then, the released adapter is the best model here.
2. **Small samples decide little.** The early 50-problem runs showed it: even a perfect score was compatible with a true accuracy
   of 93%. The full baseline scores all 3,642 problems; the status at the top says how many are scored.
3. **The model may be too strong for these test sets.** With thinking it scores
   [95.3% on AIME 2025](https://huggingface.co/ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF). Training then aims for shorter answers.
4. **Most weights stay frozen.** LoRA does not touch the 256 routed experts or the n-gram tables.
5. **Rule-based grading has limits.** It cannot judge proofs or free text, and the reference answers are sometimes wrong.
6. **Smoke runs check the pipeline only.** They used a 2-bit build of Qwen4 or a different, small model.
7. **Not benchmarked:** code, tool use, long context, and languages other than English.

## Acknowledgements

The A100 run was made on [Thunder Compute](https://www.thundercompute.com). This project has no sponsor. If [Lium](https://lium.io)
provides compute, it will be acknowledged here, in every model card and in the reports.

Built with TRL, PEFT, Transformers, vLLM and math-verify. The structure of this page follows
[Tamaki-3B-Preview](https://huggingface.co/shima-ai/Tamaki-3B-Preview).

## Links

- **Base model:** [`Qwen/Qwen4-35B-A3B`](https://huggingface.co/Qwen/Qwen4-35B-A3B), and [`Qwen/Qwen4-35B-A3B-FP8`](https://huggingface.co/Qwen/Qwen4-35B-A3B-FP8), which the A100 run served
- **Model page:** [`fuchang33/qwen4-reasoning-lab`](https://huggingface.co/fuchang33/qwen4-reasoning-lab)
- **Addition adapters:** [`Qwen3-0.6B`](https://huggingface.co/fuchang33/Qwen3-0.6B-GRPO-Addition-LoRA), [`Qwen3-1.7B`](https://huggingface.co/fuchang33/Qwen3-1.7B-GRPO-Addition-LoRA), [`Qwen3-4B`](https://huggingface.co/fuchang33/Qwen3-4B-GRPO-Addition-LoRA), trained by the GRPO loop check
- **Evaluation dataset:** [`fuchang33/qwen4-reasoning-lab-evals`](https://huggingface.co/datasets/fuchang33/qwen4-reasoning-lab-evals)
- **Documents:** [research plan](docs/research_plan.md), [statistics](docs/statistics.md), [budget](docs/compute_budget.md)

<details>
<summary><b>Repository layout</b></summary>
<br>

| | |
|:--|:--|
| [`src/qwen4lab/`](src/qwen4lab) | Grader, rewards, data cleaning, statistics, evaluation, pre-release audit |
| [`scripts/`](scripts) | One script per step: download, audit, evaluate, verify, sample, train, select, compare, plot |
| [`csrc/`](csrc) | C++17 search for 13 consecutive shared words; over 6× faster than Python, with identical test results |
| [`configs/`](configs) | Data sources, SFT and GRPO settings, pinned to specific versions |
| [`results/`](results) | Every public run and all of its answers |
| [`docs/`](docs) | [Research plan](docs/research_plan.md), [statistics](docs/statistics.md), [budget](docs/compute_budget.md), [checks before renting a GPU](docs/gate0_smoke_test.md), [pre-release audit](docs/run_audit.md) |
</details>

<details>
<summary><b>References</b></summary>
<br>

* Models: [Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B), [Welcome Qwen4](https://huggingface.co/blog/qwen4)
* GRPO: [DeepSeekMath](https://huggingface.co/papers/2402.03300); TRL's [async GRPO trainer](https://huggingface.co/docs/trl/en/async_grpo_trainer) and its [LoRA tutorial](https://huggingface.co/blog/asyncgrpo-lora-hfjobs)
* RL with LoRA: [LoRA Without Regret](https://thinkingmachines.ai/blog/lora/)
* Reporting practices we follow: [simpleRL-reason](https://github.com/hkust-nlp/simpleRL-reason) (baseline first), [open-r1](https://github.com/huggingface/open-r1) (reproduce evaluation before training), [DeepScaleR](https://github.com/agentica-project/rllm) (public evaluation logs)
</details>

Code: [Apache-2.0](LICENSE), the same as the model. Datasets keep [their own licenses](data/README.md). To cite this repository, see [CITATION.cff](CITATION.cff).

[^flips]: +6.0 points pooled, 95% CI +4.8 to +7.2, exact McNemar p < 0.001; the same four test sets resolve a flip of this size with 80% statistical power at an 8% verdict-flip rate.

[^trained]: +3.3 points pooled over the 3,639 problems of the four official sets, 95% CI +1.9 to +4.6, exact McNemar p < 0.001; mean answer length on the same problems fell from 427 to 268 tokens, so the trained model also answers about 37% faster.

[^glance]: Pooled over the four official test sets (3,642 problems). The trained model is paired against the untouched direct mode on the same 3,639 problems: 88.6% + 3.3 points = 91.9%. Per-set numbers in the trained-model block below.
