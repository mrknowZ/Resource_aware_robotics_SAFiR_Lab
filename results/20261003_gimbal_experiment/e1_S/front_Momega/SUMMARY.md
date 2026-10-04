# Paper-protocol CV — Momega (synthetic)

1456 tested samples, 3 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261003_gimbal_experiment/e1_S/front_Momega --dataset /home/holetown/resource_aware_exploration/results/20261003_gimbal_experiment/e1_S/front_Momega/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.1602 | 0.1233 | |
| resnet18 | 0.1257 | 0.0899 | 0.1539 |
| dinov2 | 0.1291 | 0.0964 | 0.1570 |
| dinov3 | 0.1272 | 0.0947 | 0.1550 |
