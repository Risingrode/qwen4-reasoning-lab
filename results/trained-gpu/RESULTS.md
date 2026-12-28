### Qwen4-35B-A3B GRPO adapter (r16, checkpoint-280) on GPU, direct (Gate 4)

Model `qwen4-35b-a3b-grpo-direct` via `http://127.0.0.1:8000/v1` (served model: `qwen4-35b-a3b-grpo-direct`).
Sampling: temperature 0.7, top-p 0.8, top-k 20, max 16384 completion tokens, 1 sample(s) per problem, reasoning effort `off`.
Run 2026-12-27T23:41:18+00:00 -> 2026-12-28T06:12:54+00:00 at commit `a47d092044fe`.
Hardware: 1x NVIDIA H200 (driver 580.65.06); checkpoint `fuchang33/qwen4-reasoning-lab-grpo-lora-r16 merged, served as qwen4-35b-a3b-grpo-direct`; vLLM 0.1.dev26393+gf247de72b, reasoning parser `qwen4`, KV cache: vLLM default (model dtype); evaluation wall time 6h31m, 1,011 completion tokens/s; platform: local workstation, gpu=H200.

| benchmark | problems | accuracy (%) | 95% CI (%) | format ok (%) | thinking truncated (%) | hit max tokens (%) | request errors (%) | mean completion tokens |
|---|---|---|---|---|---|---|---|---|
| gsm8k | 1319 | 92.4 | [90.9, 93.7] | 100.0 | 0.0 | 0.0 | 0.0 | 175 |
| math500 | 500 | 87.6 | [84.4, 90.2] | 100.0 | 0.0 | 0.0 | 0.0 | 400 |
| arc_challenge | 1170 | 95.8 | [94.5, 96.8] | 100.0 | 0.0 | 0.0 | 0.0 | 111 |
| logiqa | 650 | 87.1 | [84.3, 89.4] | 100.0 | 0.0 | 0.0 | 0.0 | 640 |
| math_rest | 500 | 86.0 | [82.7, 88.8] | 100.0 | 0.0 | 0.0 | 0.0 | 436 |
| svamp | 1000 | 93.0 | [91.2, 94.4] | 100.0 | 0.0 | 0.0 | 0.0 | 150 |
| mawps | 2647 | 91.5 | [90.4, 92.5] | 100.0 | 0.0 | 0.0 | 0.0 | 190 |
| aqua | 508 | 83.1 | [79.6, 86.1] | 100.0 | 0.0 | 0.0 | 0.0 | 131 |
| metalmath | 76921 | 91.0 | [90.8, 91.2] | 100.0 | 0.0 | 0.0 | 0.0 | 220 |
| gsm8k_train | 7469 | 92.0 | [91.4, 92.6] | 100.0 | 0.0 | 0.0 | 0.0 | 171 |
| math_train | 7316 | 85.5 | [84.7, 86.3] | 100.0 | 0.0 | 0.0 | 0.0 | 421 |

CI: 95% interval over problems (Wilson with one answer per problem, bootstrap with several). Failed requests and truncated thinking are scored as wrong.
