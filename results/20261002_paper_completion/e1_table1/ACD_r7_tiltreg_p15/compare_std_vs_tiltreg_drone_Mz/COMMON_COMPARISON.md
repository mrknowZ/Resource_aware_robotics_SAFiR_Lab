# tiltreg vs std on common samples

std: `results/20261002_paper_completion/e1_table1/ACD_r7_p15/drone_Mz` (1380 samples); tiltreg: `results/20261002_paper_completion/e1_table1/ACD_r7_tiltreg_p15/drone_Mz` (1443). Common 1380, with identical targets 1380 (compared), 22 runs, 5000 paired cluster-by-run resamples. Δ = RMSE_tiltreg − RMSE_std (< 0: tiltreg better).

| model | row | n | RMSE std (−const [CI]) | RMSE tiltreg (−const [CI]) | Δ [CI] | verdict |
|---|---|---|---|---|---|---|
| resnet18 | whole | 1380 | 0.383 (-0.325 [-0.374, -0.275]) | 0.359 (-0.349 [-0.400, -0.298]) | -0.024 [-0.044, -0.003] | tiltreg better |
| dinov2 | whole | 1380 | 0.449 (-0.259 [-0.314, -0.203]) | 0.432 (-0.276 [-0.329, -0.222]) | -0.018 [-0.041, +0.007] | no reliable difference |
| dinov3 | whole | 1380 | 0.448 (-0.260 [-0.316, -0.205]) | 0.424 (-0.284 [-0.336, -0.232]) | -0.024 [-0.049, +0.000] | no reliable difference |
