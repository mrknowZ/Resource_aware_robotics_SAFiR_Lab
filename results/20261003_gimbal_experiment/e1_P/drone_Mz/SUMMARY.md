# Paper-protocol CV — Mz (synthetic)

1456 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261003_gimbal_experiment/e1_P/drone_Mz --dataset /home/holetown/resource_aware_exploration/results/20261003_gimbal_experiment/e1_P/drone_Mz/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.6965 | 0.5875 | |
| resnet18 | 0.2489 | 0.1525 | 0.0854 |
| dinov2 | 0.3614 | 0.2435 | 0.1239 |
| dinov3 | 0.3577 | 0.2376 | 0.1227 |
