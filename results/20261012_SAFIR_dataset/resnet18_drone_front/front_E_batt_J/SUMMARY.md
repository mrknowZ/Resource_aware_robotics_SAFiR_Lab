# Paper-protocol CV — E_batt_J (real)

887 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261012_SAFIR_dataset/resnet18_drone_front/front_E_batt_J --dataset /home/holetown/resource_aware_exploration/results/20261012_SAFIR_dataset/resnet18_drone_front/front_E_batt_J/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 62.5508 | 49.4621 | |
| resnet18 | 59.0431 | 47.5357 | 0.2152 |
