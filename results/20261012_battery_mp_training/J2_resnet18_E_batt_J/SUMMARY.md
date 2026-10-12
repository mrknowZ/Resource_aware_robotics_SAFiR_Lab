# Paper-protocol CV — E_batt_J (real)

897 tested samples, 1 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261012_battery_mp_training/J2_resnet18_E_batt_J --dataset /home/holetown/resource_aware_exploration/results/20261012_battery_mp_training/J2_resnet18_E_batt_J/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 55.2613 | 39.1669 | |
| resnet18 | 54.9641 | 40.7736 | 0.1985 |
