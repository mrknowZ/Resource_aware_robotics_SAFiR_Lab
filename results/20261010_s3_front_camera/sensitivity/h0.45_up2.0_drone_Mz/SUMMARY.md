# Paper-protocol CV — Mz (real)

892 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261010_s3_front_camera/sensitivity/h0.45_up2.0_drone_Mz --dataset /home/holetown/resource_aware_exploration/results/20261010_s3_front_camera/sensitivity/h0.45_up2.0_drone_Mz/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.2316 | 0.1773 | |
| resnet18 | 0.1742 | 0.1294 | 0.1529 |
