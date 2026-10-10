# Paper-protocol CV — E_motor_J (real)

885 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261010_s3_front_camera/pair_drone_E_motor_J --dataset /home/holetown/resource_aware_exploration/results/20261010_s3_front_camera/pair_drone_E_motor_J/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 45.5740 | 35.9722 | |
| resnet18 | 28.8037 | 20.3635 | 0.1477 |
