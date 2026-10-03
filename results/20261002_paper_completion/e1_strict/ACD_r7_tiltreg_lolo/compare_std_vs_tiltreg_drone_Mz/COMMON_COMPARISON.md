# tiltreg vs std on common samples

std: `results/20261002_paper_completion/e1_strict/ACD_r7_lolo/drone_Mz` (1380 samples); tiltreg: `results/20261002_paper_completion/e1_strict/ACD_r7_tiltreg_lolo/drone_Mz` (1443). Common 1380, with identical targets 1380 (compared), 22 runs, 5000 paired cluster-by-run resamples. Δ = RMSE_tiltreg − RMSE_std (< 0: tiltreg better).

| model | row | n | RMSE std (−const [CI]) | RMSE tiltreg (−const [CI]) | Δ [CI] | verdict |
|---|---|---|---|---|---|---|
| resnet18 | whole | 1380 | 0.516 (-0.195 [-0.240, -0.148]) | 0.490 (-0.219 [-0.265, -0.168]) | -0.026 [-0.048, -0.001] | tiltreg better |
| dinov2 | whole | 1380 | 0.495 (-0.217 [-0.263, -0.168]) | 0.463 (-0.247 [-0.295, -0.196]) | -0.032 [-0.055, -0.007] | tiltreg better |
| dinov3 | whole | 1380 | 0.486 (-0.225 [-0.271, -0.179]) | 0.450 (-0.260 [-0.309, -0.209]) | -0.036 [-0.063, -0.009] | tiltreg better |
