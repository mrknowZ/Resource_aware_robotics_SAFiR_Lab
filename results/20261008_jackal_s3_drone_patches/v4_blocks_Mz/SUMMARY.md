# Paper-protocol CV — Mz (real)

952 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261008_jackal_s3_drone_patches/v4_blocks_Mz --dataset /home/holetown/resource_aware_exploration/results/20261008_jackal_s3_drone_patches/v4_blocks_Mz/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.2421 | 0.1901 | |
| resnet18 | 0.1922 | 0.1393 | 0.1508 |
| dinov2 | 0.2017 | 0.1567 | 0.1582 |
| dinov3 | 0.2007 | 0.1573 | 0.1574 |
