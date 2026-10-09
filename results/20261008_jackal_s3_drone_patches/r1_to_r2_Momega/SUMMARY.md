# Paper-protocol CV — Momega (real)

230 tested samples, 1 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261008_jackal_s3_drone_patches/r1_to_r2_Momega --dataset /home/holetown/resource_aware_exploration/results/20261008_jackal_s3_drone_patches/r1_to_r2_Momega/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.1007 | 0.0953 | |
| resnet18 | 0.0329 | 0.0270 | 0.1854 |
| dinov2 | 0.0386 | 0.0313 | 0.2173 |
| dinov3 | 0.0434 | 0.0360 | 0.2444 |
