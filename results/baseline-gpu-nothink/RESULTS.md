### Qwen4-35B-A3B base model on GPU, direct (full baseline)

Model `Qwen/Qwen4-35B-A3B-FP8` via OpenAI-compatible endpoint.
Sampling: temperature 0.7, top-p 0.8, top-k 20, max 16384 completion tokens, 1 sample per problem, reasoning effort `off`.
Run 2026-12-26T04:25:09+00:00 -> 2026-12-26T05:12:33+00:00.
Hardware: 1x NVIDIA H100 80GB; vLLM 0.6.3; evaluation wall time 0h47m; platform: Lium.

| benchmark | problems | accuracy (%) | 95% CI (%) | format ok (%) | thinking truncated (%) | hit max tokens (%) | request errors (%) | mean completion tokens |
|---|---|---|---|---|---|---|---|---|
| gsm8k | 1319 | 92.1 | [90.5, 93.5] | 99.5 | 0.0 | 0.0 | 0.0 | 241 |
| math500 | 500 | 88.6 | [85.5, 91.1] | 99.2 | 0.0 | 0.1 | 0.0 | 548 |
| arc_challenge | 1172 | 96.4 | [95.2, 97.3] | 99.7 | 0.0 | 0.0 | 0.0 | 149 |
| logiqa | 651 | 77.4 | [74.0, 80.5] | 98.7 | 0.0 | 0.2 | 0.0 | 892 |
| **total** | **3642** | **90.1** | **[89.1, 91.0]** | **99.3** | **0.0** | **0.1** | **0.0** | **428** |

CI: 95% Wilson interval over problems. Failed requests scored as wrong.
**Full baseline:** all 3,642 problems evaluated.
