# Paper-protocol CV — Mz (synthetic)

1443 tested samples, 3 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_strict/ACD_r7_tiltreg_lolo/front_Mz --dataset /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_strict/ACD_r7_tiltreg_lolo/front_Mz/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.7075 | 0.5935 | |
| resnet18 | 0.4960 | 0.3301 | 0.1707 |
| dinov2 | 0.4913 | 0.3665 | 0.1695 |
| dinov3 | 0.4789 | 0.3518 | 0.1653 |
