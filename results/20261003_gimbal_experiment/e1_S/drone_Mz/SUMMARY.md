# Paper-protocol CV — Mz (synthetic)

1456 tested samples, 3 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261003_gimbal_experiment/e1_S/drone_Mz --dataset /home/holetown/resource_aware_exploration/results/20261003_gimbal_experiment/e1_S/drone_Mz/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.7008 | 0.5908 | |
| resnet18 | 0.4106 | 0.2611 | 0.1399 |
| dinov2 | 0.4180 | 0.2890 | 0.1425 |
| dinov3 | 0.4086 | 0.2816 | 0.1392 |
