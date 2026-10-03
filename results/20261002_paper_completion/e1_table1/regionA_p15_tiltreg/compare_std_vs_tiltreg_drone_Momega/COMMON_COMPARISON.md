# tiltreg vs std on common samples

std: `results/20261002_paper_completion/e1_table1/regionA_p15/drone_Momega` (1437 samples); tiltreg: `results/20261002_paper_completion/e1_table1/regionA_p15_tiltreg/drone_Momega` (1501). Common 1437, with identical targets 1437 (compared), 22 runs, 5000 paired cluster-by-run resamples. Δ = RMSE_tiltreg − RMSE_std (< 0: tiltreg better).

| model | row | n | RMSE std (−const [CI]) | RMSE tiltreg (−const [CI]) | Δ [CI] | verdict |
|---|---|---|---|---|---|---|
| resnet18 | whole | 1437 | 0.068 (-0.073 [-0.083, -0.064]) | 0.060 (-0.081 [-0.091, -0.071]) | -0.008 [-0.013, -0.003] | tiltreg better |
| dinov2 | whole | 1437 | 0.087 (-0.054 [-0.062, -0.045]) | 0.083 (-0.058 [-0.066, -0.049]) | -0.004 [-0.009, +0.001] | no reliable difference |
| dinov3 | whole | 1437 | 0.086 (-0.055 [-0.064, -0.046]) | 0.082 (-0.059 [-0.068, -0.050]) | -0.004 [-0.008, +0.000] | no reliable difference |
