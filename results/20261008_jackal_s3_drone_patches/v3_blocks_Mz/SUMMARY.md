# Paper-protocol CV — Mz (real)

952 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261008_jackal_s3_drone_patches/v3_blocks_Mz --dataset /home/holetown/resource_aware_exploration/results/20261008_jackal_s3_drone_patches/v3_blocks_Mz/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.2472 | 0.1937 | |
| resnet18 | 0.1980 | 0.1446 | 0.1460 |
| dinov2 | 0.2085 | 0.1619 | 0.1537 |
| dinov3 | 0.2076 | 0.1628 | 0.1530 |
