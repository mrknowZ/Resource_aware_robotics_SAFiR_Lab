# Paper-protocol CV — E_motor_J (real)

1116 tested samples, 1 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261011_prior_map_cross_day/resnet18_E_motor_J --dataset /home/holetown/resource_aware_exploration/results/20261011_prior_map_cross_day/resnet18_E_motor_J/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 49.4756 | 42.3373 | |
| resnet18 | 47.0866 | 37.9272 | 0.1851 |
