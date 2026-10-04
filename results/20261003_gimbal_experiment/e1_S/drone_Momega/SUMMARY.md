# Paper-protocol CV — Momega (synthetic)

1456 tested samples, 3 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261003_gimbal_experiment/e1_S/drone_Momega --dataset /home/holetown/resource_aware_exploration/results/20261003_gimbal_experiment/e1_S/drone_Momega/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.1602 | 0.1233 | |
| resnet18 | 0.1017 | 0.0733 | 0.1236 |
| dinov2 | 0.1005 | 0.0722 | 0.1217 |
| dinov3 | 0.0984 | 0.0713 | 0.1183 |
