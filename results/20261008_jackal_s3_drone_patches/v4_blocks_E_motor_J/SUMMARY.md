# Paper-protocol CV — E_motor_J (real)

952 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261008_jackal_s3_drone_patches/v4_blocks_E_motor_J --dataset /home/holetown/resource_aware_exploration/results/20261008_jackal_s3_drone_patches/v4_blocks_E_motor_J/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 50.5018 | 40.0248 | |
| resnet18 | 33.7824 | 23.5657 | 0.1766 |
| dinov2 | 35.9281 | 26.2986 | 0.1896 |
| dinov3 | 35.5033 | 26.1544 | 0.1874 |
