# Results — paper Table I, Fig. 3 and Fig. 4 on REAL Jackal data (session 3), trained 2026-10-10

Preregistered in `results/20261008_jackal_s3_drone_patches/PROTOCOL.md`, Addenda C and D. Full tables: `TABLE1.md`
and `table1.json`. Figures: `fig_table1.png` and `fig3_fig4.png`. 885 patches, each with a drone view and a
front-camera view ≤ 5 m, with identical labels and 5 spatial-block folds.

## Table I — drone (UAV) vs front camera (UGV), ResNet18 (the paper's model)
| Target | RMSE drone | RMSE front | Paper figure (front − drone) / front | Verdict |
|---|---|---|---|---|
| Vibration Mz | 0.170 | 0.173 | +1.6 % [−16.2, +13.3] | no reliable difference |
| Bumpiness Mω | 0.0308 | 0.0287 | −7.3 % [−29.9, +7.7] | no reliable difference |
| Energy Mp (motor J) | 28.3 | 26.6 | −6.7 % [−18.5, −1.4] | **front better** |

- **DINOv2 and DINOv3 (Mz):** no overall difference. The drone is reliably better on loose gravel and transitions.
- **The paper's result (drone 21 % better) is NOT reproduced on this data.** Two likely reasons:
  1. Here the front patches are only 2–5 m ahead, where the D435 still resolves the ground. The paper's advantage comes
     largely from high vegetation and occlusion, which this site does not have.
  2. Neither view beats knowing the surface type, and both see the surface type equally well.
- **Energy — front camera better.** This is mainly packed gravel (16.3 J front vs 24.5 J drone). A plausible but
  unproven cause: the oblique front view shows the slope ahead, and packed-gravel energy is slope-driven (stated in
  Addendum C).

## Fig. 3 — error vs distance from the front camera (Mz, ResNet18, 1 seed)
RMSE rises steadily with distance, as in the paper:
- 0.171 at 2–3 m, 0.179 at 4–5 m, 0.185 at 6–8 m, 0.222 at 8–9 m and 0.289 at 9–10 m.
- The drone is 0.170, which matches the best front-camera distance. **The trend is reproduced.**

## Fig. 4 — drone patches blurred to simulate distance (Mz, ResNet18, 1 seed)
- RMSE: 0.172 with no blur, 0.175–0.192 at 4–6 m, 0.204 at 7–8 m and 0.228 at 10 m.
- The **upward trend is reproduced**. The 2 m point (0.208) is an outlier from one seed.

## Phase 1 (drone only, 952 patches) — `results/20261008_jackal_s3_drone_patches/v4*_blocks_*`
- **Smoothed labels:** no change.
- **Energy Mp:** ResNet18 33.5 J vs 50.5 J for the constant.
- **Straight driving only:** Mz ResNet18 0.165, its best value so far.
- None beats the surface oracle.
- **Training failure:** DINOv2 Mω straight-only had 2 of 15 trainings stuck at epoch 1 (fold 4, seeds 1–2). This is
  reported as found; the run was not rerun.
- **Crashes:** three Table I runs crashed with GPU out-of-memory and were rerun unchanged. The crashed outputs are in
  `_OOM_FAILED_20261010/`.

## Limits
- The front-camera mount is estimated (0.50 m, 3.5° up), not measured.
- One day, one speed, no high vegetation.
- The Fig. 3 and Fig. 4 curves are 1 seed each.
