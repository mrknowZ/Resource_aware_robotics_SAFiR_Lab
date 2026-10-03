# Paper-protocol CV — Mz (synthetic)

1380 tested samples, 3 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_strict/ACD_r7_lolo/drone_Mz --dataset /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_strict/ACD_r7_lolo/drone_Mz/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.7114 | 0.5997 | |
| resnet18 | 0.5283 | 0.3660 | 0.1828 |
| dinov2 | 0.4970 | 0.3552 | 0.1718 |
| dinov3 | 0.4871 | 0.3429 | 0.1685 |
