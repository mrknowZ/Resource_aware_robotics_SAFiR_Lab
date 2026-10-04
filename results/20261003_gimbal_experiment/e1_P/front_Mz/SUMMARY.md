# Paper-protocol CV — Mz (synthetic)

1456 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261003_gimbal_experiment/e1_P/front_Mz --dataset /home/holetown/resource_aware_exploration/results/20261003_gimbal_experiment/e1_P/front_Mz/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.6965 | 0.5875 | |
| resnet18 | 0.3298 | 0.2050 | 0.1134 |
| dinov2 | 0.4824 | 0.3497 | 0.1655 |
| dinov3 | 0.4713 | 0.3357 | 0.1617 |
