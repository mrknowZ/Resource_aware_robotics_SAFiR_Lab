# Replication at a third location on Rural Australia (Location D) — 2026-10-02

**Answer: R1 and R2 replicate a third time.** Simulation only, on props we placed. Details and evidence: `WORKLOG.md`.

| Result | Region A | Location C (`../20261002_second_location/`) | **Location D (here)** |
|---|---|---|---|
| Ground (tilt / bumps σ) | 0.9° / 0.15 m | 3.0° / 0.35 m | **0.6° / 0.01 m** |
| R1 map ranks strips correctly (9 checkpoints) | 9/9 | 9/9 | **9/9** |
| R1 map beats the constant | 9/9 (RMSE 0.19–0.27 vs 0.55) | 9/9 (0.54–0.60 vs 0.91) | **9/9 (0.52–0.58 vs 0.89)** |
| R2 planned vs straight, measured Mz × m | 1.22 vs 24.07 (−95 %) | 2.01 vs 24.74 (−92 %) | **1.98 vs 15.05 (−87 %)** |
| R2 detour length | +21 % | +21 % | **+44 %** |
| R2 gates | all PASS | all PASS | **5/6 PASS** (planned 4: drone tilt 10.03° > 10.0°) |
| Truth dataset acceptance | PASS | FAIL (one run < 10 samples) | **PASS** |

![plan](plan_dinov2_s0/drive_plan.png)

- Location D: ≈ 290 m south of Region A, wide open flat ground (`experiments/20261002_locD_survey/D/top_scene.png`).
  Same strip fills, new order (W→E coarse rock, smooth, fine gravel), seed 3, east–west lanes.
- Truth (clean dataset medians): smooth 0.001, fine gravel 0.957, coarse rock 1.897.
- Same pattern as at Location C: the **ranking transfers, the calibration does not** (rock predicted 1.07–1.18 vs
  1.90 measured); no backbone is consistently best across the three sites.

## Limits
Simulation only; one start/goal pair per site; DINOv2 seed-0 map for R2; 3 drives per path; the purplish line south
of the site was treated as a no-go line without knowing what it is.
