## B_gravel_packed_to_loose

| path | length m | ΣMz (Mz·m) | ΣMω (Mω·m) | motor energy J | Mz / Mω / energy / length vs shortest | Pareto |
|---|---|---|---|---|---|---|
| shortest | 11.2 | 5.20 | 1.265 | 1117 | 1.00 / 1.00 / 1.00 / 1.00 | yes |
| least vibration Mz | 11.2 | 5.14 | 1.254 | 1125 | 0.99 / 0.99 / 1.01 / 1.00 | yes |
| least bumpiness Mω | 11.2 | 5.14 | 1.253 | 1124 | 0.99 / 0.99 / 1.01 / 1.00 | yes |
| least motor energy | 11.2 | 5.35 | 1.298 | 1107 | 1.03 / 1.03 / 0.99 / 1.00 | yes |
| mix: Mz + Mω + energy | 11.2 | 5.14 | 1.253 | 1123 | 0.99 / 0.99 / 1.01 / 1.00 | yes |
| robot actually drove (reference, not a candidate) | 18.0 | 5.92 | 1.456 | 1262 | 1.14 / 1.15 / 1.13 / 1.62 | — |

Same path as another setting: mix: Mz + Mω = least bumpiness Mω

Robot route: 70% of its cells known to the model (unknown cells not counted).

Choice rule: Pareto set only; a detour must beat the shortest path by at least 5% on the weighted score.

| mission profile (weights on Mz, Mω, energy, length) | chosen path | its score (shortest = sum of weights) |
|---|---|---|
| balanced (1, 1, 1, 0) | shortest | 3.000 (shortest 3.000) |
| gentle ride (sensors, data quality) (1, 1, 0.25, 0) | shortest | 2.250 (shortest 2.250) |
| low battery (0.25, 0.25, 1, 0) | shortest | 1.500 (shortest 1.500) |
| in a hurry (0.25, 0.25, 0.25, 1) | shortest | 1.750 (shortest 1.750) |
