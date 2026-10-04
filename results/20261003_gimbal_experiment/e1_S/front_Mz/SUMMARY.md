# Paper-protocol CV — Mz (synthetic)

1456 tested samples, 3 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261003_gimbal_experiment/e1_S/front_Mz --dataset /home/holetown/resource_aware_exploration/results/20261003_gimbal_experiment/e1_S/front_Mz/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.7008 | 0.5908 | |
| resnet18 | 0.5577 | 0.3710 | 0.1902 |
| dinov2 | 0.5444 | 0.4064 | 0.1857 |
| dinov3 | 0.5296 | 0.3907 | 0.1807 |
