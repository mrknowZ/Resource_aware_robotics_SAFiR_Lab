# tiltreg vs std on common samples

std: `results/20261002_paper_completion/e1_strict/ACD_r7_lolo/drone_Momega` (1380 samples); tiltreg: `results/20261002_paper_completion/e1_strict/ACD_r7_tiltreg_lolo/drone_Momega` (1443). Common 1380, with identical targets 1380 (compared), 22 runs, 5000 paired cluster-by-run resamples. Δ = RMSE_tiltreg − RMSE_std (< 0: tiltreg better).

| model | row | n | RMSE std (−const [CI]) | RMSE tiltreg (−const [CI]) | Δ [CI] | verdict |
|---|---|---|---|---|---|---|
| resnet18 | whole | 1380 | 0.114 (-0.046 [-0.055, -0.036]) | 0.109 (-0.050 [-0.060, -0.040]) | -0.005 [-0.008, -0.001] | tiltreg better |
| dinov2 | whole | 1380 | 0.107 (-0.053 [-0.066, -0.041]) | 0.102 (-0.057 [-0.069, -0.046]) | -0.004 [-0.009, +0.001] | no reliable difference |
| dinov3 | whole | 1380 | 0.107 (-0.053 [-0.065, -0.042]) | 0.101 (-0.058 [-0.069, -0.048]) | -0.006 [-0.011, +0.001] | no reliable difference |
