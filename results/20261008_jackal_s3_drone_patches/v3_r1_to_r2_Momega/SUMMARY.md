# Paper-protocol CV — Momega (real)

255 tested samples, 1 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261008_jackal_s3_drone_patches/v3_r1_to_r2_Momega --dataset /home/holetown/resource_aware_exploration/results/20261008_jackal_s3_drone_patches/v3_r1_to_r2_Momega/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.0958 | 0.0897 | |
| resnet18 | 0.0654 | 0.0559 | 0.2234 |
| dinov2 | 0.0518 | 0.0439 | 0.1769 |
| dinov3 | 0.0521 | 0.0443 | 0.1780 |
