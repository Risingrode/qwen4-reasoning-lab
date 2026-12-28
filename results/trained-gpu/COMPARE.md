| benchmark | n | direct | thinking | diff (pts) | 95% CI (pts) | p |
|---|---|---|---|---|---|---|
| **all (primary)** | 3639 | 88.6 | 91.9 | +3.3 | [+1.9, +4.6] | 0.000 |
| gsm8k | 1319 | 88.5 | 92.4 | +3.9 | [+1.7, +6.2] | 0.003 (Holm) |
| math500 | 500 | 84.0 | 87.6 | +3.6 | [-0.6, +8.0] | 0.127 (Holm) |
| arc_challenge | 1170 | 94.0 | 95.8 | +1.8 | [+0.1, +3.6] | 0.119 (Holm) |
| logiqa | 650 | 82.8 | 87.1 | +4.3 | [+0.6, +8.0] | 0.104 (Holm) |

Test: exact McNemar, paired by problem; CI: bootstrap over problems.
