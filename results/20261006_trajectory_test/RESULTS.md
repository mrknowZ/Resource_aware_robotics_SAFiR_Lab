# Held-out-layout trajectory-outcome test — results (2026-10-06). SIMULATION ONLY (HERCULES, simulated Husky)

Pre-registration: `PREREGISTRATION.md` (commit 824ac22, 18:51:33 UTC, before the first capture at 18:51:48) with
amendment A1 (missing cost-map value). Step log: `WORKLOG.md`. Script: `scripts/trajectory_test.py`.

## Verdict (primary test: 10 fresh drives on the held-out layout, seed 1; no seed-1 window in training)
| Output (drive level) | Image-head MAE | vs constant / nominal | vs speed-only head | Pre-registered verdict |
|---|---|---|---|---|
| Mean vibration Mz | 0.148 | 0.273 (diff −0.125, CI −0.223…−0.003) | 0.272 (−0.124, CI −0.220…−0.010) | **PASS** |
| Mean angular vibration Momega | 0.029 | 0.066 (−0.037, CI −0.061…−0.008) | 0.062 (−0.033, CI −0.056…−0.009) | **PASS** |
| Max tilt (deg) | 4.27 | 6.69 (−2.42, CI −3.48…−0.80) | 5.48 (−1.21, CI −1.98…−0.38) | **PASS** |
| Time T (s) | 4.54 | nominal 7.62 (−3.08, CI −6.47…−0.16) | 5.69 (−1.16, CI −2.32…+0.02) | not shown |
| Mean speed loss ΔV (m/s) | 0.058 | 0.092 (−0.034, CI −0.076…+0.004) | 0.075 (−0.016, CI −0.033…+0.002) | not shown |
| Discovered area A | — | within ±10 % on **2/10** drives (needs ≥ 8) | — | **FAIL** |
| Closest obstacle d_min | — | within ±0.75 m on **9/10** drives (needs ≥ 8) | — | pass (but geometry gate needs both → **FAIL**) |

CI = 95 % cluster bootstrap by drive, 5000 resamples. With 10 test drives "not shown" means not shown, not "no effect".
Energy was not tested (failed validation, `results/20261006_sprint/ENERGY_VERDICT.md`).

**Secondary test** (8 earlier planner drives on the same held-out layout, already inspected before — not used for the
verdict): image head beats both baselines on all five learned outputs (`score_secondary/`). These drives have no LiDAR,
so geometry is not testable there.

**Sensitivity** (to_H_lane_01 excluded, the drive affected by A1): Momega and tilt still pass; Mz vs constant becomes
−0.132, CI −0.237…+0.005 (not shown) — the Mz pass is fragile. `score_primary_excl_lane01/`.

## What the numbers mean (read before presenting)
- The Mz gain comes mostly from **between-route** differences: the two obstacle-pass routes stay off the strips and the
  image head predicts them low (0.08 / 0.11 vs measured 0.02 / 0.01) while the image-free heads predict ≈ 0.34. On the
  strip routes it is weaker (to_H_lane_02 measured 0.89, predicted 0.53).
- The constant tilt baseline is weak by construction (training mean of per-window tilt, 3.6°, compared with a
  drive-level maximum); the speed-only head is the fair comparison, and the image head also beats it.
- 3 of 10 test drives got STUCK on the strips at 0.5–0.7 m/s (to_H_lane_03 at 13 of 31 m, to_H_lane_04 at 22 m,
  to_H_curve_03 late). They stay in the test as pre-registered; they dominate the time errors (to_H_lane_03: measured
  28 s to the stall, predicted 49 s). Low-speed sticking is itself an outcome the model does not yet predict.
- Speed control overshoots at low v_ref (cruise ratio 1.25–1.76 at v_ref 0.5) — a controller property, recorded.

## Geometry failure — diagnosis so far (open)
Area is under-predicted by 15–24 % on the completed drives (d_min fine). Diagnostic (not changing the verdict):
- Scan spacing: the predictor used 0.35 m between scans (its validated default); these drives scanned every ≈ 0.09 m
  (10 Hz). At 0.09 m spacing the errors shrink by 4–6 points only (still 2/10). `diag_geometry_spacing0p09/`.
- The seed-0 validation that set the ±10 % tolerance measured area from every 2nd scan (`every_nth_scan: 2`), the
  trajectory labels from every scan: the tolerance was calibrated against a slightly different measurement. The obstacle
  routes (east side, E 15.5–16.5) are worst (−18 to −24 %). Next: recompute measured area with the validation's
  definition and check survey coverage around the east routes.

## Area failure — cause found (post-hoc, verdict unchanged; WORKLOG 22:00)
The label counted every LiDAR cell, but 10–17 % of them lie outside the drone survey, which the predictor cannot see;
the tolerance had been set on survey-region area. Measured on the survey region (every 2nd scan, as the tolerance),
reference-path predictions are within 8 % on all 7 completed drives (−2.6 … −7.9 %); of the 3 stalled drives two miss
(+45.5 %, +12.3 %). With every scan the completed drives are −6.6 … −10.3 % (≈ −8 % bias), 8/10 within ±10 %.
`diag_area/`. Next test: one area definition for label and prediction, pre-registered before new drives.

## Inputs and checks
- Captures: `results/20261006_trajectory_captures_prep/runs/20261006_185148_capture_set/manifest.jsonl` (30 drives:
  S 7 slopes, T 13 training layout, H 10 held-out). Labels: `labels_new/` (+ earlier `labels_existing/`).
- Training: 65 drives, 748 windows (367 with a cost map: seed 0 and Track D). 18 seed-1 drives excluded (10 to_H + 8 pm).
- Cost maps (DINOv2, Region A seed-0 checkpoint): seed 0 `costmap_train_seed0/dinov2/` (built here; two builds
  identical), seed 1 `results/20260930_costmap_heldout/seed0/dinov2/`, Track D `results/20261002_third_location/costmap/seed0/dinov2/`.
- Leak / layout / LiDAR checks: all passed (WORKLOG). Ridge α by drive-grouped CV: image heads 1–10, image-free 10–1000.
- Outputs: `score_primary/` (scores.json, predictions.csv), `score_secondary/`, `score_primary_excl_lane01/`,
  `geometry_seed1/`, `refs/`.
