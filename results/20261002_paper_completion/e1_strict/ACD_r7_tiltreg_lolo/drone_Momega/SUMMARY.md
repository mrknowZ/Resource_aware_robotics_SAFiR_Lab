# Paper-protocol CV — Momega (synthetic)

1443 tested samples, 3 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_strict/ACD_r7_tiltreg_lolo/drone_Momega --dataset /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_strict/ACD_r7_tiltreg_lolo/drone_Momega/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.1582 | 0.1246 | |
| resnet18 | 0.1119 | 0.0824 | 0.1514 |
| dinov2 | 0.1023 | 0.0754 | 0.1383 |
| dinov3 | 0.1009 | 0.0744 | 0.1365 |
