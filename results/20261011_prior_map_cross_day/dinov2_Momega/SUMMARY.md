# Paper-protocol CV — Momega (real)

1116 tested samples, 1 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261011_prior_map_cross_day/dinov2_Momega --dataset /home/holetown/resource_aware_exploration/results/20261011_prior_map_cross_day/dinov2_Momega/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.0655 | 0.0569 | |
| dinov2 | 0.0332 | 0.0246 | 0.1156 |
