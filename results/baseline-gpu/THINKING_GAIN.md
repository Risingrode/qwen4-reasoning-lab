| benchmark | n | direct | thinking | diff (pts) | 95% CI (pts) | p |
|---|---|---|---|---|---|---|
| **all (primary)** | 3642 | 88.6 | 92.3 | +3.7 | [+2.4, +5.1] | 0.000 |
| gsm8k | 1319 | 88.5 | 92.9 | +4.4 | [+2.2, +6.7] | 0.000 (Holm) |
| math500 | 500 | 84.0 | 88.0 | +4.0 | [-0.4, +8.4] | 0.130 (Holm) |
| arc_challenge | 1172 | 94.0 | 96.9 | +2.9 | [+1.2, +4.5] | 0.003 (Holm) |
| logiqa | 651 | 82.6 | 86.3 | +3.7 | [+0.0, +7.4] | 0.130 (Holm) |

Test: exact McNemar, paired by problem; CI: bootstrap over problems.
