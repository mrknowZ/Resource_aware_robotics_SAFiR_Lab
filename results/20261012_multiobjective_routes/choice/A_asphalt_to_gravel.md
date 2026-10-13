## A_asphalt_to_gravel

| path | length m | ΣMz (Mz·m) | ΣMω (Mω·m) | motor energy J | Mz / Mω / energy / length vs shortest | Pareto |
|---|---|---|---|---|---|---|
| shortest | 15.3 | 9.13 | 1.673 | 1224 | 1.00 / 1.00 / 1.00 / 1.00 | yes |
| least vibration Mz | 15.3 | 9.02 | 1.633 | 1196 | 0.99 / 0.98 / 0.98 / 1.00 | yes |
| least bumpiness Mω | 15.3 | 9.02 | 1.633 | 1196 | 0.99 / 0.98 / 0.98 / 1.00 | yes |
| least motor energy | 15.3 | 9.02 | 1.633 | 1195 | 0.99 / 0.98 / 0.98 / 1.00 | yes |
| mix: Mz + Mω | 15.3 | 9.02 | 1.633 | 1196 | 0.99 / 0.98 / 0.98 / 1.00 | yes |
| alternative 1 (spatially different) | 15.7 | 9.10 | 1.784 | 1251 | 1.00 / 1.07 / 1.02 / 1.03 | no (beaten on all) |
| alternative 2 (spatially different) | 19.8 | 11.20 | 2.131 | 1411 | 1.23 / 1.27 / 1.15 / 1.29 | no (beaten on all) |
| robot actually drove (reference, not a candidate) | 17.3 | 9.03 | 1.633 | 1194 | 0.99 / 0.98 / 0.98 / 1.13 | — |

Same path as another setting: mix: Mz + Mω + energy = least motor energy

Robot route: 87% of its cells known to the model (unknown cells not counted).

Choice rule: Pareto set only; a detour must beat the shortest path by at least 5% on the weighted score.

| mission profile (weights on Mz, Mω, energy, length) | chosen path | its score (shortest = sum of weights) |
|---|---|---|
| balanced (1, 1, 1, 0) | shortest | 3.000 (shortest 3.000) |
| gentle ride (sensors, data quality) (1, 1, 0.25, 0) | shortest | 2.250 (shortest 2.250) |
| low battery (0.25, 0.25, 1, 0) | shortest | 1.500 (shortest 1.500) |
| in a hurry (0.25, 0.25, 0.25, 1) | shortest | 1.750 (shortest 1.750) |
