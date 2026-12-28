### Qwen4-35B-A3B base model on GPU, thinking (Gate 1)

Model `qwen4-35b-a3b-uncensored` via `http://127.0.0.1:8080/v1` (served model: `qwen4-35b-a3b-uncensored`).
Sampling: temperature 1.0, top-p 0.95, top-k 20, max 16384 completion tokens, 1 sample(s) per problem, reasoning effort `high`.
Run 2026-12-28T05:14:22+00:00 -> 2026-12-28T07:50:02+00:00 at commit `8611bd5d445c`.
Hardware: 1x NVIDIA H200 (driver 580.65.06); checkpoint `qwen4-35b-a3b-uncensored` (GGUF IQ2_XS); served by llama.cpp `llama-server` (built from source, no reasoning parser), KV cache quantized `-ctk q8_0 -ctv q8_0`; evaluation wall time 2h35m, 217 completion tokens/s; platform: local workstation.

| benchmark | problems | accuracy (%) | 95% CI (%) | format ok (%) | thinking truncated (%) | hit max tokens (%) | request errors (%) | mean completion tokens |
|---|---|---|---|---|---|---|---|---|
| gsm8k | 1319 | 95.0 | [93.7, 96.0] | 100.0 | 0.0 | 0.0 | 0.0 | 328 |
| math500 | 500 | 91.0 | [88.2, 93.2] | 100.0 | 0.0 | 0.0 | 0.0 | 1029 |
| arc_challenge | 1172 | 98.3 | [97.4, 98.9] | 100.0 | 0.0 | 0.0 | 0.0 | 268 |
| logiqa | 651 | 90.0 | [87.5, 92.1] | 100.0 | 0.0 | 0.0 | 0.0 | 1173 |

CI: 95% interval over problems (Wilson with one answer per problem, bootstrap with several). Failed requests and truncated thinking are scored as wrong.
