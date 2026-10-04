# Paper-protocol CV — Momega (synthetic)

1456 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261003_gimbal_experiment/e1_P/front_Momega --dataset /home/holetown/resource_aware_exploration/results/20261003_gimbal_experiment/e1_P/front_Momega/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.1535 | 0.1183 | |
| resnet18 | 0.0676 | 0.0441 | 0.0768 |
| dinov2 | 0.1082 | 0.0767 | 0.1229 |
| dinov3 | 0.1063 | 0.0744 | 0.1206 |
