# Paper-protocol CV — E_motor_J (real)

887 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261012_SAFIR_dataset/resnet18_drone_front/front_E_motor_J --dataset /home/holetown/resource_aware_exploration/results/20261012_SAFIR_dataset/resnet18_drone_front/front_E_motor_J/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 46.0877 | 36.3411 | |
| resnet18 | 27.1942 | 18.4040 | 0.1428 |
