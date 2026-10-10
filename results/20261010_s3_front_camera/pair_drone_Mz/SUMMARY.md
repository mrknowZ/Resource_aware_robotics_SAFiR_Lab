# Paper-protocol CV — Mz (real)

885 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261010_s3_front_camera/pair_drone_Mz --dataset /home/holetown/resource_aware_exploration/results/20261010_s3_front_camera/pair_drone_Mz/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.2306 | 0.1766 | |
| resnet18 | 0.1720 | 0.1290 | 0.1623 |
| dinov2 | 0.1882 | 0.1470 | 0.1754 |
| dinov3 | 0.1870 | 0.1447 | 0.1747 |
