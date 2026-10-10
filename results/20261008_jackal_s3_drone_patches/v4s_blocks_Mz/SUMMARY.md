# Paper-protocol CV — Mz (real)

824 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261008_jackal_s3_drone_patches/v4s_blocks_Mz --dataset /home/holetown/resource_aware_exploration/results/20261008_jackal_s3_drone_patches/v4s_blocks_Mz/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.2299 | 0.1781 | |
| resnet18 | 0.1689 | 0.1251 | 0.1326 |
| dinov2 | 0.1984 | 0.1529 | 0.1556 |
| dinov3 | 0.2073 | 0.1603 | 0.1626 |
