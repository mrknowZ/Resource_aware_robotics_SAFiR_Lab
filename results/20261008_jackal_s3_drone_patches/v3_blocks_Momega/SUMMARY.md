# Paper-protocol CV — Momega (real)

952 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261008_jackal_s3_drone_patches/v3_blocks_Momega --dataset /home/holetown/resource_aware_exploration/results/20261008_jackal_s3_drone_patches/v3_blocks_Momega/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.0607 | 0.0506 | |
| resnet18 | 0.0329 | 0.0230 | 0.1465 |
| dinov2 | 0.0335 | 0.0238 | 0.1440 |
| dinov3 | 0.0334 | 0.0242 | 0.1441 |
