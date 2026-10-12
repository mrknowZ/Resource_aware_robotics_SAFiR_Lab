# Paper-protocol CV — E_batt_drive_J (real)

571 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261012_battery_mp_training/J1_dinov3_E_batt_drive_J --dataset /home/holetown/resource_aware_exploration/results/20261012_battery_mp_training/J1_dinov3_E_batt_drive_J/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 57.0877 | 44.3951 | |
| dinov3 | 50.5193 | 42.0279 | 0.1884 |
