# tiltreg vs std on common samples

std: `results/20261002_paper_completion/e1_table1/ACD_r7_p15/drone_Momega` (1380 samples); tiltreg: `results/20261002_paper_completion/e1_table1/ACD_r7_tiltreg_p15/drone_Momega` (1443). Common 1380, with identical targets 1380 (compared), 22 runs, 5000 paired cluster-by-run resamples. Δ = RMSE_tiltreg − RMSE_std (< 0: tiltreg better).

| model | row | n | RMSE std (−const [CI]) | RMSE tiltreg (−const [CI]) | Δ [CI] | verdict |
|---|---|---|---|---|---|---|
| resnet18 | whole | 1380 | 0.077 (-0.079 [-0.092, -0.067]) | 0.070 (-0.086 [-0.100, -0.073]) | -0.007 [-0.011, -0.002] | tiltreg better |
| dinov2 | whole | 1380 | 0.098 (-0.058 [-0.073, -0.044]) | 0.093 (-0.063 [-0.077, -0.051]) | -0.005 [-0.010, +0.000] | no reliable difference |
| dinov3 | whole | 1380 | 0.097 (-0.059 [-0.073, -0.046]) | 0.092 (-0.065 [-0.078, -0.053]) | -0.006 [-0.011, -0.000] | tiltreg better |
