# Paper-protocol CV — Mz (real)

230 tested samples, 1 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261008_jackal_s3_drone_patches/r1_to_r2_Mz --dataset /home/holetown/resource_aware_exploration/results/20261008_jackal_s3_drone_patches/r1_to_r2_Mz/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.1721 | 0.1394 | |
| resnet18 | 0.1944 | 0.1615 | 0.1427 |
| dinov2 | 0.1907 | 0.1588 | 0.1400 |
| dinov3 | 0.1933 | 0.1596 | 0.1419 |
