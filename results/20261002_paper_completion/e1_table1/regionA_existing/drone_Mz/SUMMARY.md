# Paper-protocol CV — Mz (synthetic)

888 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/regionA_existing/drone_Mz --dataset /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/regionA_existing/drone_Mz/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.6649 | 0.5499 | |
| resnet18 | 0.3527 | 0.2350 | 0.1291 |
| dinov2 | 0.3716 | 0.2736 | 0.1360 |
| dinov3 | 0.3680 | 0.2715 | 0.1347 |
