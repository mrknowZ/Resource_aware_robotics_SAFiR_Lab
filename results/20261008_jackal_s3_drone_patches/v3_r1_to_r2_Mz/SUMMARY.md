# Paper-protocol CV — Mz (real)

255 tested samples, 1 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261008_jackal_s3_drone_patches/v3_r1_to_r2_Mz --dataset /home/holetown/resource_aware_exploration/results/20261008_jackal_s3_drone_patches/v3_r1_to_r2_Mz/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.1717 | 0.1309 | |
| resnet18 | 0.1909 | 0.1604 | 0.1402 |
| dinov2 | 0.1932 | 0.1611 | 0.1419 |
| dinov3 | 0.1950 | 0.1655 | 0.1432 |
