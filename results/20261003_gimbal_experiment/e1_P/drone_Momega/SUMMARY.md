# Paper-protocol CV — Momega (synthetic)

1456 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261003_gimbal_experiment/e1_P/drone_Momega --dataset /home/holetown/resource_aware_exploration/results/20261003_gimbal_experiment/e1_P/drone_Momega/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.1535 | 0.1183 | |
| resnet18 | 0.0516 | 0.0333 | 0.0586 |
| dinov2 | 0.0812 | 0.0556 | 0.0922 |
| dinov3 | 0.0811 | 0.0554 | 0.0922 |
