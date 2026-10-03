# Paper-protocol CV — Mz (synthetic)

1443 tested samples, 3 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_strict/ACD_r7_tiltreg_lolo/drone_Mz --dataset /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_strict/ACD_r7_tiltreg_lolo/drone_Mz/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.7075 | 0.5935 | |
| resnet18 | 0.4993 | 0.3403 | 0.1729 |
| dinov2 | 0.4644 | 0.3261 | 0.1606 |
| dinov3 | 0.4508 | 0.3177 | 0.1559 |
