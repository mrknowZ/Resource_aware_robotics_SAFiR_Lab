# Table I in the paper's layout — Jackal j100_0751, session 3 (REAL data)

Paper (Fortin et al., Table I): RMSE of ResNet18 trained on UGV front-camera patches vs on UAV patches; improvement =
100 · (UGV − UAV) / UGV. The paper reports the UAV better by 21.37 % on average and by 37.35 % in high vegetation.
Ours: same 887 spots seen by both cameras, front patches 2–5 m ahead, depth-measured mount (0.452 m, 3.7° up), paper
protocol (fine-tuned ResNet18, 3 seeds, 5 spatial folds). 95 % CI from a cluster bootstrap over 10 m stretches.
Source numbers: `RESULTS.md` (same folder), made by `scripts/field/eval_drone_front.py`.

## All terrain (n = 887)

| Metric | UGV (front) RMSE | UAV (drone) RMSE | Improvement [95 % CI] | Verdict |
|---|---|---|---|---|
| Mz (vibration) | 0.175 | 0.167 | +4.3 % [−8.3, +14.3] | no reliable difference |
| Mω (bumpiness) | 0.0284 | 0.0317 | −11.5 % [−42.9, +9.1] | no reliable difference |
| Mp (battery energy, J per patch) | 58.4 | 56.0 | +4.2 % [−2.8, +9.9] | no reliable difference |
| Average of the three | | | −1.0 % | paper: +21.37 % |

## Vegetation (our grass, n = 252; short grass, no high vegetation was driven)

| Metric | UGV (front) RMSE | UAV (drone) RMSE | Improvement [95 % CI] | Verdict |
|---|---|---|---|---|
| Mz | 0.159 | 0.187 | −17.6 % [−37.0, +3.5] | no reliable difference |
| Mω | 0.0404 | 0.0477 | −17.9 % [−59.4, +16.0] | no reliable difference |
| Mp | 67.9 | 61.2 | +9.9 % [+0.8, +14.8] | **drone better** |
| Average of the three | | | −8.5 % | paper (high vegetation): +37.35 % |

Extra (not in the paper): motor energy V·(I_L+I_R) at 50 Hz — front 26.4 J, drone 28.8 J, −8.9 % [−22.9, −2.2], front
better. Baselines (all terrain, Mz): constant guess 0.230, surface type 0.167 — both cameras ≈ knowing the surface type.

**Verdict:** the paper's drone advantage is NOT reproduced on the Jackal at 2–5 m. Likely reasons: front patches only
2–5 m away (little blur), short grass instead of high vegetation, one day / one speed, Mp per patch is coarse (1 Hz).
