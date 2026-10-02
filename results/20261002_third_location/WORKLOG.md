# Work log — replication at a third location (Location D) on RA01 (2026-10-02)

Same questions, criteria and protocol as `results/20261002_second_location/` (R1 map ranking ≥ 8/9 and beats the
constant ≥ 8/9; R2 planned < 50 % of straight measured Mz × m in every pair; all gates PASS), fixed before driving.
Simulation only.

## Step 1 — site
- Wider search with the fixed survey (all points reached): `rae survey locsearch2 --alt 120` at 5 points 150–280 m out
  → `experiments/20261002_locsearch2_survey/`. W150/E150 of the first search rejected (clutter, tree shadows).
- **Location D** (S2 photo, then `rae survey locD --alt 60 --point D:-285:80` → `experiments/20261002_locD_survey/D/`):
  ≈ 290 m south of Region A and ≈ 210 m from Location C. Wide open bare ground with trails. Tree canopy north
  (edge N ≈ −270), a thin purplish line across the south (N ≈ −302 at E 45 to −310 at E 115; nature unknown — wire,
  pipe or render artefact — treated as a no-go line), one small shrub at E 75.7 N −279.4, fence posts far NE.
- **Track D:** E–W lanes again (≈ 30 m free N–S). Strips N −296…−284; W→E S1 **coarse_rock** E 66.5–74.5, S2 **smooth**
  76.5–84.5, S3 **fine_gravel** 86.5–94.5 (an order not used before), seed 3. Lanes E 65 ↔ 96. Margins: shrub 4.6 m,
  line ≥ 8 m, canopy ≥ 14 m.

## Step 2 — Track D built; ground; truth drives
- `build_test_track.py --spec track_D_spec.json --seed 3 --out track_D` (`track_D_build.txt`): 384 coarse + 1728 fine
  (= Region A counts); parked IMU 105.4/s. Track C destroyed first (its data are complete).
- **Ground (`ground_slope.json`):** Track D tilt **0.62°**, bumps σ **0.01 m**, range 0.19 m — almost flat and smooth
  (Region A 0.94° / 0.15 m; Track C 2.98° / 0.35 m). So the three sites span three kinds of ground.
- Truth drives `run_truth.sh` (8 lanes N −286…−294, alternating E/W, same protocol as Track C), log `run_truth.log`.
  The drone-station fix is in place for these drives (Track C drives ran without it).
- 06:05–06:16 UTC, `run_truth.log`, `track_D/captures.md`: **7 valid, 1 stalled** (ttd_run03, N −290 east, stuck in the
  coarse rock — the first strip eastbound — at t = 9 s; kept and flagged). **0 retries** in 8 drives (Track C: 5 of its
  captures needed a retry before the drone-station fix) — supports the fix. First placement ≈ 210 m from Track C: PASS.
- Strip Mz: smooth < fine < coarse in **7/7** valid runs; smooth ≈ 0.001 (flat ground), fine 0.50–1.39, coarse 1.37–2.31.
- **Dataset** `datasets/20261002_third_location_trackD_wingates` (identical recipe): 130 samples, 15–22 per run,
  **acceptance PASS**. Rejections: speed variation 11 (Track C 34, Region A held-out 2), invalid motion 31 (47 / 31) —
  consistent with ground roughness driving Track C's losses.
- Registration: median 0.36 m, p95 2.8 m, one outlier 10.7 m (max; not investigated); 6 Husky-in-patch removed →
  `..._clean`: 124 samples; **truth medians smooth 0.001 (n 41), fine 0.957 (26), coarse 1.897 (13)**.

## Step 3 — R1 (map) at Location D: PASS; plan
- Frames (`take_frames.log`): 6 frames, 20.7–20.8 m, 18.7 mm/px, tilt 0.1°. Cost maps `run_costmap.sh` → `costmap/`,
  `costmap/r1_summary.json`: **order correct 9/9, beats the constant 9/9** (RMSE 0.52–0.58 vs constant 0.893).
  Predicted smooth 0.13–0.25 / fine 0.49–0.60 / coarse 1.07–1.18 vs measured 0.001 / 0.957 / 1.897: rock
  under-predicted again (calibration does not transfer). DINOv2 is not the best here (0.56–0.58; ResNet18 0.53–0.55,
  DINOv3 0.52–0.54) — no consistent backbone order across sites.
- Plan (`run_plan.sh` → `plan_dinov2_s0/`): straight 33.0 m (8 m each of coarse, smooth, fine); **planned 48.1 m**
  south of the strips (outside 46.3 m, fine gravel 1.8 m), between two small depth obstacles near E 62 and E 94 at
  N −300, 2.5 m from the no-go line. The detour is longer here (+46 %) than at Region A and Track C (+21 %).
- Drive test `run_drive_test.sh` (3 + 3, Region A controller), criterion fixed: planned < 50 % of straight per pair.

## Step 4 — R2 drive test at Location D (06:25–06:35 UTC; `run_drive_test.log`, `drive_test_analysis/DRIVES.md`)

| Drive | Capture | Driven (m) | Measured Mz × m | Predicted Mz × m | Gates |
|---|---|---|---|---|---|
| straight 1 | `experiments/20261002_022533_cmd_straight01_capture` | 32.8 | 14.59 | 14.71 | PASS |
| planned 2 | `experiments/20261002_022657_cmd_planned02_capture` | 47.1 | **1.06** | 7.47 | PASS |
| straight 3 | `experiments/20261002_022856_cmd_straight03_capture` | 32.8 | 13.52 | 14.71 | PASS |
| planned 4 | `experiments/20261002_023021_cmd_planned04_capture` | 47.1 | **2.70** | 7.36 | **FAIL: drone tilt p95 10.03° (> 10.0)** |
| straight 5 | `experiments/20261002_023220_cmd_straight05_capture` | 32.8 | 17.03 | 14.71 | PASS |
| planned 6 | `experiments/20261002_023344_cmd_planned06_capture` | 47.1 | **2.19** | 7.47 | PASS |

- **Straight 15.05 vs planned 1.98 Mz × m on average: −87 %** for a 44 % longer drive. Every pair 0.07–0.20 < 0.5 →
  vibration criterion **PASS**. **One gate failure:** planned 4, drone tilt p95 10.03° vs the 10.0° limit (the drone's
  photo gate; the Husky IMU measurement is unaffected). Not retried (rule: retry only if nothing was driven). Without
  it: 1.62 vs 15.05 (−89 %). The pre-set "all gates PASS" is therefore NOT fully met; reported as is.
- Per region measured / predicted: coarse rock 1.50–2.05 / 1.32; fine gravel 0.34–0.88 / 0.34–0.53; smooth
  0.0004–0.0007 / 0.19; off-track ground 0.0012–0.0015 / 0.18. Straight totals are lower than at Track C (15 vs 25)
  because the smooth strip and the ground here are almost flat.
- **0 retries** in the whole drive test (Track C before the station fix: all 3 planned drives needed one).
