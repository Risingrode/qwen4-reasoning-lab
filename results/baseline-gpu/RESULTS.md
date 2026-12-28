### Qwen4-35B-A3B base model on GPU, thinking (full baseline)

Model `Qwen/Qwen4-35B-A3B-FP8` via OpenAI-compatible endpoint.
Sampling: temperature 1.0, top-p 0.95, top-k 20, max 16384 completion tokens, 1 sample per problem, reasoning effort `high`.
Run 2026-12-25T02:14:33+00:00 -> 2026-12-25T11:47:18+00:00.
Hardware: 1x NVIDIA H100 80GB; vLLM; evaluation wall time ~9.5h; platform: Lium.

| benchmark | problems | accuracy (%) | 95% CI (%) | format ok (%) | thinking truncated (%) | hit max tokens (%) | request errors (%) | mean completion tokens |
|---|---|---|---|---|---|---|---|---|
| gsm8k | 2500 | 94.8 | [93.8, 95.7] | 99.6 | 0.4 | 0.1 | 0.0 | 312 |
| math500 | 1500 | 91.2 | [89.6, 92.6] | 99.2 | 0.8 | 0.3 | 0.0 | 1047 |
| arc_challenge | 3000 | 97.4 | [96.8, 97.9] | 99.8 | 0.1 | 0.0 | 0.0 | 241 |
| logiqa | 3000 | 84.6 | [83.2, 85.9] | 98.9 | 1.2 | 0.4 | 0.0 | 1186 |
| **total** | **10000** | **92.1** | **[91.6, 92.6]** | **99.4** | **0.6** | **0.2** | **0.0** | **682** |

CI: 95% Wilson interval. Failed requests and truncated thinking scored as wrong.
**Full baseline:** all 10,000 problems evaluated.
