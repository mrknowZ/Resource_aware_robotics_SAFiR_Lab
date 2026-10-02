# Paper-protocol CV — Mz (synthetic)

888 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/regionA_existing/front_Mz --dataset /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/regionA_existing/front_Mz/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.6649 | 0.5499 | |
| resnet18 | 0.3441 | 0.2307 | 0.1261 |
| dinov2 | 0.3776 | 0.2753 | 0.1382 |
| dinov3 | 0.3520 | 0.2539 | 0.1287 |
