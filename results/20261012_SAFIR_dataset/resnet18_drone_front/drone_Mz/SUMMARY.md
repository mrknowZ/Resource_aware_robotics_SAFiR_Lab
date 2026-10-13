# Paper-protocol CV — Mz (real)

887 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261012_SAFIR_dataset/resnet18_drone_front/drone_Mz --dataset /home/holetown/resource_aware_exploration/results/20261012_SAFIR_dataset/resnet18_drone_front/drone_Mz/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.2304 | 0.1762 | |
| resnet18 | 0.1695 | 0.1279 | 0.1594 |
