# Lium GPU grant: second request

Lium takes requests by email ([lium.io/grants](https://lium.io/grants)): write to **support@lium.io from the address of your Lium
account**, say what you are building, link to it, and name the **GPU model and the hours**. Credit expires after 90 days, and
requests that credit Lium publicly are preferred. The first request was declined because "the project repository does not yet show
a working baseline evaluation with results".

## Before sending

- [ ] Run **Actions → GPU baseline on Lium** (README, *Reproduce*). It runs on a Lium GPU and commits both runs and the table on the
      homepage. The $5 signup credit covers part of it.
- [ ] Look at the homepage: the *Results* section shows the baseline and the trained model.
- [ ] Put the measured tokens per answer and speed into [`budget.py`](../src/qwen4lab/budget.py), run
      `python -m qwen4lab.budget`, and copy the new hours to [compute_budget.md](compute_budget.md), the README and the table below.
- [ ] Gate 1 is decided — thinking is +6.0 points ahead, so direct mode is the target ([research_plan.md](research_plan.md)).
- [ ] Fill in every `[bracket]`.

---

**To:** support@lium.io
**Subject:** GPU grant request: Qwen4 Reasoning Lab (baseline and GRPO round 1 done on an H200)

Hi Lium team,

You declined my first request because the repository did not yet show a working baseline evaluation with results. It does now,
and one round of training on top of it: https://github.com/Risingrode/qwen4-reasoning-lab#evaluation

**The question.** Qwen4-35B-A3B can think before it answers, or answer directly. How much accuracy does thinking add, and can it be
trained into the direct answers with rewards that a program can check? I compare two LoRA adapters, SFT on the model's own verified
answers and async GRPO, with the untouched model.

**Baseline.** All 3,642 problems of four official test sets, both modes, on one NVIDIA H200. Every answer is in the repository,
and every number is recomputed from them before it is published.

| Benchmark | Thinking | Tokens | Direct | Tokens |
|---|---|---|---|---|
| GSM8K | 95.0% | 328 | 88.5% | 272 |
| MATH-500 | 91.0% | 1,029 | 84.0% | 628 |
| ARC-Challenge | 98.3% | 268 | 94.0% | 176 |
| LogiQA | 90.0% | 1,173 | 82.6% | 1,040 |

Thinking is worth 6.0 points over all problems (95% CI +4.8 to +7.2, exact McNemar p < 0.001). By the rule I fixed before the
run, the training target is more right answers in the direct mode.

**Training, round 1.** One round of async GRPO on a single H200: 280 updates, LoRA r16, adapter published on Hugging Face
([`fuchang33/qwen4-reasoning-lab-grpo-lora-r16`](https://huggingface.co/fuchang33/qwen4-reasoning-lab-grpo-lora-r16)). The trained model was
then scored on all 100,000 problems of the suite, direct mode
([`results/trained-gpu/`](https://github.com/Risingrode/qwen4-reasoning-lab/tree/master/results/trained-gpu)): **+3.3 points** over the
four official sets (95% CI +1.9 to +4.6, p < 0.001) — 54% of the thinking gap recovered in direct answers alone — with answers
37% shorter on the same problems (427 to 268 tokens on average), so about 37% faster to answer.

**What was checked before asking for compute.** The graders judge all 44,986 answers with a known verdict correctly. 206 training
rows that overlapped a test set were removed. The training code has run real TRL steps on a small random Qwen4. The four
test sets together can show a gain of about 1.3 points; the 100,000-problem suite shows 0.3. The trained model's +3.3 is more
than ten times the suite's resolution — a difference these tests can see, not one they have to take on faith.

**Request: 176 H200 GPU-hours.** A stage that fails its check ends the spending, and unused credit stays unused.

| Stage | GPUs | GPU-hours |
|---|---|---|
| Baseline on H200: the 100,000-problem suite, both modes | 1x H200 | 15 |
| Sampling, SFT and its validation | 1x H200 | 22 |
| Async GRPO: one GPU generates, one trains | 2x H200 | 43 |
| Final comparison: three models, one answer per problem on the 100,000-problem suite | 1x H200 | 61 |
| Reserve, 25% | | 35 |

The derivation is in the repository: https://github.com/Risingrode/qwen4-reasoning-lab/blob/master/docs/compute_budget.md

**What you get.** Adapters with model cards on Hugging Face, every answer of every run, and a report that is published whatever it
shows. "GPU compute for this work was provided by Lium (lium.io)" goes into the README, every model card and the report, plus a post
on X when the results are out.

Best regards,
[your name]
[GitHub: Risingrode, X: @your_handle]
