## C_asphalt_area

| path | length m | ΣMz (Mz·m) | ΣMω (Mω·m) | motor energy J | Mz / Mω / energy / length vs shortest | Pareto |
|---|---|---|---|---|---|---|
| shortest | 19.7 | 7.66 | 1.708 | 1446 | 1.00 / 1.00 / 1.00 / 1.00 | yes |
| least vibration Mz | 19.7 | 6.95 | 1.429 | 1319 | 0.91 / 0.84 / 0.91 / 1.00 | yes |
| least bumpiness Mω | 19.7 | 6.99 | 1.419 | 1313 | 0.91 / 0.83 / 0.91 / 1.00 | yes |
| least motor energy | 19.7 | 7.02 | 1.420 | 1305 | 0.92 / 0.83 / 0.90 / 1.00 | yes |
| mix: Mz + Mω + energy | 19.7 | 6.99 | 1.420 | 1306 | 0.91 / 0.83 / 0.90 / 1.00 | yes |
| mix: Mz + Mω | 19.7 | 6.95 | 1.422 | 1314 | 0.91 / 0.83 / 0.91 / 1.00 | yes |
| alternative 1 (spatially different) | 22.9 | 8.31 | 1.722 | 1564 | 1.09 / 1.01 / 1.08 / 1.16 | no (beaten on all) |
| robot actually drove (reference, not a candidate) | 21.7 | 7.41 | 1.496 | 1359 | 0.97 / 0.88 / 0.94 / 1.10 | — |

Robot route: 94% of its cells known to the model (unknown cells not counted).

Choice rule: Pareto set only; a detour must beat the shortest path by at least 5% on the weighted score.

| mission profile (weights on Mz, Mω, energy, length) | chosen path | its score (shortest = sum of weights) |
|---|---|---|
| balanced (1, 1, 1, 0) | mix: Mz + Mω + energy | 2.646 (shortest 3.000) |
| gentle ride (sensors, data quality) (1, 1, 0.25, 0) | mix: Mz + Mω | 1.967 (shortest 2.250) |
| low battery (0.25, 0.25, 1, 0) | mix: Mz + Mω + energy | 1.339 (shortest 1.500) |
| in a hurry (0.25, 0.25, 0.25, 1) | mix: Mz + Mω + energy | 1.662 (shortest 1.750) |
