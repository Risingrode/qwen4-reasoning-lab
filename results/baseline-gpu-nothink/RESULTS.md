### Qwen4-35B-A3B base model on GPU, direct (Gate 1)

Model `qwen4-35b-a3b-uncensored` via `http://127.0.0.1:8080/v1` (served model: `qwen4-35b-a3b-uncensored`).
Sampling: temperature 0.7, top-p 0.8, top-k 20, max 16384 completion tokens, 1 sample(s) per problem, reasoning effort `off`.
Run 2026-12-28T07:48:05+00:00 -> 2026-12-28T09:52:15+00:00 at commit `8611bd5d445c`.
Hardware: 1x NVIDIA H200 (driver 580.65.06); checkpoint `qwen4-35b-a3b-uncensored` (GGUF IQ2_XS); served by llama.cpp `llama-server` (built from source, no reasoning parser), KV cache quantized `-ctk q8_0 -ctv q8_0`; evaluation wall time 2h04m, 209 completion tokens/s; platform: local workstation.

| benchmark | problems | accuracy (%) | 95% CI (%) | format ok (%) | thinking truncated (%) | hit max tokens (%) | request errors (%) | mean completion tokens |
|---|---|---|---|---|---|---|---|---|
| gsm8k | 1319 | 88.5 | [86.6, 90.1] | 100.0 | 0.0 | 0.0 | 0.0 | 272 |
| math500 | 500 | 84.0 | [80.5, 87.0] | 100.0 | 0.0 | 0.0 | 0.0 | 628 |
| arc_challenge | 1172 | 94.0 | [92.5, 95.2] | 100.0 | 0.0 | 0.0 | 0.0 | 176 |
| logiqa | 651 | 82.6 | [79.5, 85.4] | 100.0 | 0.0 | 0.0 | 0.0 | 1040 |

CI: 95% interval over problems (Wilson with one answer per problem, bootstrap with several). Failed requests and truncated thinking are scored as wrong.
