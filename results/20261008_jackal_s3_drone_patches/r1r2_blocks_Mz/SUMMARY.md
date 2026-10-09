# Paper-protocol CV — Mz (real)

982 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261008_jackal_s3_drone_patches/r1r2_blocks_Mz --dataset /home/holetown/resource_aware_exploration/results/20261008_jackal_s3_drone_patches/r1r2_blocks_Mz/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.2206 | 0.1732 | |
| resnet18 | 0.1853 | 0.1372 | 0.1408 |
| dinov2 | 0.1875 | 0.1426 | 0.1424 |
| dinov3 | 0.1903 | 0.1432 | 0.1444 |
