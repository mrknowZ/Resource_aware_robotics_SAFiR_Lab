# Paper-protocol CV — Mz (real)

768 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261008_jackal_s3_drone_patches/train_Mz --dataset /home/holetown/resource_aware_exploration/results/20261008_jackal_s3_drone_patches/train_Mz/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.2400 | 0.1909 | |
| resnet18 | 0.1806 | 0.1333 | 0.1333 |
| dinov2 | 0.1771 | 0.1287 | 0.1308 |
| dinov3 | 0.1837 | 0.1367 | 0.1357 |
