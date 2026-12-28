### Qwen4-35B-A3B base model on GPU, thinking (Gate 1)

Model `qwen4-35b-a3b-uncensored` via `http://127.0.0.1:8080/v1` (served model: `qwen4-35b-a3b-uncensored`).
Sampling: temperature 1.0, top-p 0.95, top-k 20, max 16384 completion tokens, 1 sample(s) per problem, reasoning effort `high`.
Run 2026-12-28T05:14:22+00:00 -> 2026-12-28T07:50:02+00:00 at commit `8611bd5d445c`.
Hardware: 1x NVIDIA A10 (driver 620.70.10); checkpoint `qwen4-35b-a3b-uncensored` (GGUF IQ2_XS); served by llama.cpp `llama-server` (built from source, no reasoning parser), KV cache quantized `-ctk q8_0 -ctv q8_0`; evaluation wall time 2h35m, 217 completion tokens/s; platform: local workstation.

| benchmark | problems | accuracy (%) | 95% CI (%) | format ok (%) | thinking truncated (%) | hit max tokens (%) | request errors (%) | mean completion tokens |
|---|---|---|---|---|---|---|---|---|
| gsm8k | 1319 | 92.9 | [91.4, 94.1] | 100.0 | 0.0 | 0.0 | 0.0 | 328 |
| math500 | 500 | 88.0 | [84.9, 90.6] | 100.0 | 0.0 | 0.0 | 0.0 | 1029 |
| arc_challenge | 1172 | 96.9 | [95.8, 97.8] | 100.0 | 0.0 | 0.0 | 0.0 | 268 |
| logiqa | 651 | 86.3 | [83.5, 88.8] | 100.0 | 0.0 | 0.0 | 0.0 | 1173 |

CI: 95% interval over problems (Wilson with one answer per problem, bootstrap with several). Failed requests and truncated thinking are scored as wrong.
