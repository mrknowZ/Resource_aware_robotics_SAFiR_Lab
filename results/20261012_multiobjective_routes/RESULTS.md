# Multi-objective route choice: Mz + Mω + motor energy on real drone images (2026-10-12)

**REAL data** (Jackal j100_0751, session 3 drone clips), **offline**: nothing here was driven. Code:
`ml/costmap/multiobjective.py` (bumpiness layer `w_W` and `choose()` added) and `scripts/field/multiobjective_drone_routes.py`.
Inputs: `maps_clip.npz` from `scripts/field/plan_from_drone_image.py` (DINOv2 predictions, model retrained without any
training point within 25 m of the clip). The re-run reproduced the earlier routes of `results/20261012_clip_planning/`
exactly (same lengths and predicted means for all 15 routes). Reproduce: `run_planner.sh` (GPU, ~1 min per clip), then
`run_choice.sh` (CPU, seconds).

## How the planner chooses one path
1. **Hard rules first:** unknown cells (the model has not seen such ground) and cells outside the image are blocked.
   No clearance or tilt layer exists from one drone image, so this runs under an explicit OFFLINE research fallback.
2. **Candidates:** Dijkstra on 6 weight settings of the normalised maps (each map ÷ its median): shortest, least Mz,
   least Mω, least motor energy, Mz+Mω+energy, Mz+Mω; plus up to 2 spatially different alternatives.
3. **Score** each candidate in real units: ΣMz and ΣMω along the path (value × metres), motor energy (J), length.
4. **Pareto set:** a path beaten on every metric by another path is dropped.
5. **Mission profile:** each metric ÷ the shortest path's value, weighted sum; lowest wins. A detour must beat the
   shortest path by **≥ 5 %** on that score, otherwise the shortest path is kept (smaller predicted gains are inside the
   model's error; within-surface differences were not reliable in earlier tests).

Profiles (weights on Mz, Mω, energy, length): balanced (1, 1, 1, 0); gentle ride (1, 1, 0.25, 0); low battery
(0.25, 0.25, 1, 0); in a hurry (0.25, 0.25, 0.25, 1). The weights are a mission choice, not learned.

## Result
| Clip | Surfaces | Chosen (all four profiles) | Predicted vs shortest (Mz / Mω / energy / length) |
|---|---|---|---|
| A asphalt → gravel lot | one main surface | **shortest** (no detour gains ≥ 5 %) | best candidate 0.99 / 0.98 / 0.98 / 1.00 |
| B packed → loose gravel | one surface | **shortest** | best candidate 0.99 / 0.99 / 1.01 / 1.00 |
| C asphalt road, grass, sidewalk | real surface choice | **route on asphalt/sidewalk** (mix paths) | 0.91 / 0.83 / 0.90 / 1.00 |

Clip C: the chosen route has **−17 % bumpiness, −9 % vibration, −10 % motor energy for the same length** (19.7 m).
"Shortest" is one of many equal-length grid routes; its tie-break crosses the grass, so avoiding the grass costs no
extra distance here. The route the robot really drove (21.7 m) scores 0.97 / 0.88 / 0.94 / 1.10 — between the two.
In C the candidates that avoid the grass differ from each other by < 1 %, so the four profiles in effect pick the same
route; they would only split where one path is smoother but another uses less energy.

## Limits (honest)
- **Predicted, not measured:** no candidate was driven; the gain is the model's prediction.
- **No obstacle or tilt layer:** parked cars are avoided only because they are "unknown". Not safe for autonomous use.
- **Motor energy, not battery Mp** per cell (battery is 1 Hz: too coarse per 1.5 m).
- The 5 % minimum gain is a chosen rule (`--min-gain`), stated here so it can be changed.
- One day, one speed (≈ 0.54 m/s): time = length / v_ref; the speed input is not learned yet.

## Per-clip tables and figures
`choice/<clip>.md`, `choice/<clip>.json` (all candidates with cells, scores, choices), `choice/<clip>.png`
(routes on the drone image; thick = chosen). Planner output per clip in `<clip>/` (routes, known map, maps_clip.npz).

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

