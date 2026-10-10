# Paper-protocol CV — Momega (real)

952 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261008_jackal_s3_drone_patches/v4_blocks_Momega --dataset /home/holetown/resource_aware_exploration/results/20261008_jackal_s3_drone_patches/v4_blocks_Momega/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.0605 | 0.0506 | |
| resnet18 | 0.0328 | 0.0231 | 0.1490 |
| dinov2 | 0.0331 | 0.0236 | 0.1457 |
| dinov3 | 0.0330 | 0.0239 | 0.1452 |
