# Paper-protocol CV — E_motor_J (real)

230 tested samples, 1 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261010_s3_front_camera/fused_r1_to_r2_E_motor_J --dataset /home/holetown/resource_aware_exploration/results/20261010_s3_front_camera/fused_r1_to_r2_E_motor_J/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 68.0291 | 62.2739 | |
| resnet18 | 61.7108 | 52.9514 | 0.2426 |
