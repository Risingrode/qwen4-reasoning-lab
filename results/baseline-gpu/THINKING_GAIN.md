| benchmark | n | direct | thinking | diff (pts) | 95% CI (pts) | p |
|---|---|---|---|---|---|---|
| **all (primary)** | 3642 | 88.6 | 94.6 | +6.0 | [+4.8, +7.2] | 0.000 |
| gsm8k | 1319 | 88.5 | 95.0 | +6.5 | [+4.5, +8.6] | 0.000 (Holm) |
| math500 | 500 | 84.0 | 91.0 | +7.0 | [+2.8, +11.2] | 0.002 (Holm) |
| arc_challenge | 1172 | 94.0 | 98.3 | +4.3 | [+2.7, +5.8] | 0.000 (Holm) |
| logiqa | 651 | 82.6 | 90.0 | +7.4 | [+3.7, +10.9] | 0.000 (Holm) |

Test: exact McNemar, paired by problem; CI: bootstrap over problems.
