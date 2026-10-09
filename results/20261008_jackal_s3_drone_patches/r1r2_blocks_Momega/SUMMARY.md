# Paper-protocol CV — Momega (real)

982 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261008_jackal_s3_drone_patches/r1r2_blocks_Momega --dataset /home/holetown/resource_aware_exploration/results/20261008_jackal_s3_drone_patches/r1r2_blocks_Momega/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.0591 | 0.0484 | |
| resnet18 | 0.0288 | 0.0191 | 0.1300 |
| dinov2 | 0.0305 | 0.0207 | 0.1336 |
| dinov3 | 0.0299 | 0.0207 | 0.1320 |
