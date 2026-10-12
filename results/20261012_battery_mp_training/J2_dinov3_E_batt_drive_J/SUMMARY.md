# Paper-protocol CV — E_batt_drive_J (real)

897 tested samples, 1 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261012_battery_mp_training/J2_dinov3_E_batt_drive_J --dataset /home/holetown/resource_aware_exploration/results/20261012_battery_mp_training/J2_dinov3_E_batt_drive_J/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 55.0491 | 41.6635 | |
| dinov3 | 56.6856 | 43.7735 | 0.2055 |
