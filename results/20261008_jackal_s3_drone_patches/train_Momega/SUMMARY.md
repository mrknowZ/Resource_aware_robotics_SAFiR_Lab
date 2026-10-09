# Paper-protocol CV — Momega (real)

768 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261008_jackal_s3_drone_patches/train_Momega --dataset /home/holetown/resource_aware_exploration/results/20261008_jackal_s3_drone_patches/train_Momega/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.0436 | 0.0284 | |
| resnet18 | 0.0243 | 0.0143 | 0.1045 |
| dinov2 | 0.0290 | 0.0196 | 0.1213 |
| dinov3 | 0.0302 | 0.0212 | 0.1267 |
