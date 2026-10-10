# Paper-protocol CV — Momega (real)

824 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261008_jackal_s3_drone_patches/v4s_blocks_Momega --dataset /home/holetown/resource_aware_exploration/results/20261008_jackal_s3_drone_patches/v4s_blocks_Momega/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.0591 | 0.0484 | |
| resnet18 | 0.0300 | 0.0211 | 0.1246 |
| dinov2 | 0.0516 | 0.0369 | 0.1928 |
| dinov3 | 0.0294 | 0.0214 | 0.1204 |
