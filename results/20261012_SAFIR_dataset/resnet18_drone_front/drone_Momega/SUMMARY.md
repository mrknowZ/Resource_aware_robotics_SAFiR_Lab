# Paper-protocol CV — Momega (real)

887 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261012_SAFIR_dataset/resnet18_drone_front/drone_Momega --dataset /home/holetown/resource_aware_exploration/results/20261012_SAFIR_dataset/resnet18_drone_front/drone_Momega/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.0550 | 0.0454 | |
| resnet18 | 0.0321 | 0.0225 | 0.1297 |
