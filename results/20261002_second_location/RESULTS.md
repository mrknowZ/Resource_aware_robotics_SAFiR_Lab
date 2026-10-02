# Replication at a second location on Rural Australia — 2026-10-02

**Question (user, 2026-10-02):** every simulated result so far came from one place (the Region A test track). Do they
hold at a different place on the map?

**Answer: the two main results replicate; one supporting finding does not.** Simulation only, on props we placed;
nothing here is evidence about real terrain.

| Result | Region A (before) | Location C (today) | Verdict (criteria fixed before driving) |
|---|---|---|---|
| R1: models trained at Region A rank the strips correctly from 20 m photos | 9/9 checkpoints; RMSE 0.19–0.27 vs constant 0.55 | **9/9**; RMSE 0.54–0.60 vs constant 0.91 | **PASS** (order 9/9, beats constant 9/9) — weaker: ranking transfers, calibration does not |
| R2: the cost-map path is smoother than the straight line | 1.22 vs 24.07 Mz × m (−95 %), +21 % length | **2.01 vs 24.74 Mz × m (−92 %)**, +21 % length | **PASS** (every pair < 50 %) |
| R3: speed hardly depends on throttle; top speed ≈ 0.88 m/s | measured on a 0.9° uphill smooth strip | 1.33 m/s at throttle 0.55 on a 1.6° downhill strip; throttle 0.02 from rest does not move | **Does not replicate** — Region A artefact (slope, already moving) |

![drive plan](plan_dinov2_s0/drive_plan.png)

## The second location (Location C)
- ≈ 140 m south-east of Region A, across the road; open bare ground with trails, a wire fence north, the roadside
  fence west, two boulders south, trees east (`experiments/20261002_locC_survey/C/top_scene.png`). A first candidate
  (B) was rejected as too cluttered.
- Same strip fills and object counts as Region A (2112 objects), a new seed (2) and a new order (W→E smooth, coarse
  rock, fine gravel). Lanes run **east–west** (the free area is 35 m E–W but 26 m N–S).
- Ground: tilt 3.0° and bumps σ 0.35 m (Region A 0.9°, 0.15 m) (`ground_slope.json`).

## Truth, map and drive test
- 8 truth drives, 7 valid (one stalled in the coarse rock, kept and flagged). Strip Mz (clean dataset medians):
  smooth 0.025, fine gravel 0.944, coarse rock 1.938 — same order as Region A (0.004 / 0.718 / 1.292), all higher.
- The dataset built with the identical settings **fails its own acceptance** (one run has 6 < 10 samples): the
  motion gates reject more windows on this ground (speed variation 34 vs 2). Gates were not relaxed; it is used only
  for per-strip medians, not for training.
- Cost maps: `costmap/r1_summary.json`. Plan: `plan_dinov2_s0/`. Drives: `drive_test_analysis/DRIVES.md`.

## Problems found and fixed on the way (details in `WORKLOG.md`, knowledge base)
1. `rae survey` stopped short of far points (20 s RPC timeout) → re-issue until within 1 m; verified (miss 0.29 m).
2. `Rig.place` could not place 140 m away (slow closing + 60 s limit) → keep moving when far; verified (135 m).
3. The drone settled 1.0–1.2 m off its station and 5 captures refused to start → velocity closing after 6 s;
   verified once (on station in 9.5 s in the case that failed 4/4).
4. Lane ends were fixed at Region A's northings → derived from the layout; east/west lanes added.
5. The planner's fence rule fitted only Region A → repeatable no-go lines.

## Limits
- Simulation only; one second location; one start/goal pair; DINOv2 seed 0 map for R2; 3 drives per path.
- The map under-predicts rock and gravel at the new place (it learned Region A's label range).
- Captures (~3 GB) are in `experiments/20261002_*_ttc_*`, `*_cmc_*` and not in git; datasets in `datasets/` not in git.

**Update (same day):** replicated again at a third location (flat ground) — `results/20261002_third_location/RESULTS.md`:
R1 9/9 and 9/9, R2 −87 % (one drone-tilt gate failure at 10.03° vs 10.0°).
