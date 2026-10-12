# Paper-protocol CV — E_batt_J (real)

571 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261012_battery_mp_training/J1_dinov3_E_batt_J --dataset /home/holetown/resource_aware_exploration/results/20261012_battery_mp_training/J1_dinov3_E_batt_J/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 56.0652 | 43.6425 | |
| dinov3 | 49.8596 | 41.4980 | 0.1864 |
