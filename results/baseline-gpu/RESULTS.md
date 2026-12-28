### Qwen4-35B-A3B base model on GPU, thinking (full baseline)

Model `Qwen/Qwen4-35B-A3B-FP8` via OpenAI-compatible endpoint.
Sampling: temperature 1.0, top-p 0.95, top-k 20, max 16384 completion tokens, 1 sample per problem, reasoning effort `high`.
Run 2026-12-26T03:12:18+00:00 -> 2026-12-26T04:18:47+00:00.
Hardware: 1x NVIDIA H100 80GB; vLLM 0.6.3; evaluation wall time 1h06m; platform: Lium.

| benchmark | problems | accuracy (%) | 95% CI (%) | format ok (%) | thinking truncated (%) | hit max tokens (%) | request errors (%) | mean completion tokens |
|---|---|---|---|---|---|---|---|---|
| gsm8k | 1319 | 94.5 | [93.2, 95.6] | 99.7 | 0.2 | 0.0 | 0.0 | 298 |
| math500 | 500 | 92.4 | [89.7, 94.5] | 99.4 | 0.6 | 0.2 | 0.0 | 987 |
| arc_challenge | 1172 | 97.1 | [96.0, 97.9] | 99.8 | 0.1 | 0.0 | 0.0 | 226 |
| logiqa | 651 | 83.7 | [80.6, 86.4] | 98.9 | 0.9 | 0.3 | 0.0 | 1124 |
| **total** | **3642** | **92.8** | **[92.0, 93.6]** | **99.5** | **0.4** | **0.1** | **0.0** | **612** |

CI: 95% Wilson interval over problems. Failed requests and truncated thinking scored as wrong.
**Full baseline:** all 3,642 problems evaluated.
