# tiltreg vs std on common samples

std: `results/20261002_paper_completion/e1_table1/regionA_p15/drone_Mz` (1437 samples); tiltreg: `results/20261002_paper_completion/e1_table1/regionA_p15_tiltreg/drone_Mz` (1501). Common 1437, with identical targets 1437 (compared), 22 runs, 5000 paired cluster-by-run resamples. Δ = RMSE_tiltreg − RMSE_std (< 0: tiltreg better).

| model | row | n | RMSE std (−const [CI]) | RMSE tiltreg (−const [CI]) | Δ [CI] | verdict |
|---|---|---|---|---|---|---|
| resnet18 | whole | 1437 | 0.359 (-0.317 [-0.359, -0.277]) | 0.310 (-0.365 [-0.410, -0.319]) | -0.048 [-0.076, -0.022] | tiltreg better |
| dinov2 | whole | 1437 | 0.422 (-0.254 [-0.294, -0.217]) | 0.396 (-0.280 [-0.319, -0.238]) | -0.026 [-0.048, -0.004] | tiltreg better |
| dinov3 | whole | 1437 | 0.414 (-0.262 [-0.304, -0.222]) | 0.393 (-0.283 [-0.324, -0.240]) | -0.021 [-0.042, -0.001] | tiltreg better |
