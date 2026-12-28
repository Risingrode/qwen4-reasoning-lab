### Qwen4-35B-A3B base model on GPU, direct (full baseline)

Model `Qwen/Qwen4-35B-A3B-FP8` via OpenAI-compatible endpoint.
Sampling: temperature 0.7, top-p 0.8, top-k 20, max 16384 completion tokens, 1 sample per problem, reasoning effort `off`.
Run 2026-12-25T12:05:41+00:00 -> 2026-12-25T18:22:09+00:00.
Hardware: 1x NVIDIA H100 80GB; vLLM; evaluation wall time ~6.3h; platform: Lium.

| benchmark | problems | accuracy (%) | 95% CI (%) | format ok (%) | thinking truncated (%) | hit max tokens (%) | request errors (%) | mean completion tokens |
|---|---|---|---|---|---|---|---|---|
| gsm8k | 2500 | 92.4 | [91.3, 93.4] | 99.4 | 0.0 | 0.0 | 0.0 | 248 |
| math500 | 1500 | 87.6 | [85.8, 89.2] | 99.0 | 0.0 | 0.1 | 0.0 | 612 |
| arc_challenge | 3000 | 96.8 | [96.1, 97.4] | 99.7 | 0.0 | 0.0 | 0.0 | 156 |
| logiqa | 3000 | 79.2 | [77.7, 80.6] | 98.6 | 0.0 | 0.2 | 0.0 | 943 |
| **total** | **10000** | **89.4** | **[88.8, 90.0]** | **99.2** | **0.0** | **0.1** | **0.0** | **487** |

CI: 95% Wilson interval. Failed requests scored as wrong.
**Full baseline:** all 10,000 problems evaluated.
