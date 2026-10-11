# Paper-protocol CV — Mz (real)

1116 tested samples, 1 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261011_prior_map_cross_day/dinov2_Mz --dataset /home/holetown/resource_aware_exploration/results/20261011_prior_map_cross_day/dinov2_Mz/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.2595 | 0.2293 | |
| dinov2 | 0.2224 | 0.1854 | 0.1741 |
