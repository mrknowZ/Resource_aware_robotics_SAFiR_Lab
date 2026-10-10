# Paper-protocol CV — Mz (real)

230 tested samples, 1 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261010_s3_front_camera/fused_r1_to_r2_Mz --dataset /home/holetown/resource_aware_exploration/results/20261010_s3_front_camera/fused_r1_to_r2_Mz/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.1551 | 0.1174 | |
| resnet18 | 0.1789 | 0.1524 | 0.1665 |
