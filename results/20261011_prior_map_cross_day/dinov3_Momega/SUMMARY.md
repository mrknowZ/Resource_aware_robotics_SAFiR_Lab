# Paper-protocol CV — Momega (real)

1116 tested samples, 1 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261011_prior_map_cross_day/dinov3_Momega --dataset /home/holetown/resource_aware_exploration/results/20261011_prior_map_cross_day/dinov3_Momega/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.0655 | 0.0569 | |
| dinov3 | 0.0326 | 0.0235 | 0.1135 |
