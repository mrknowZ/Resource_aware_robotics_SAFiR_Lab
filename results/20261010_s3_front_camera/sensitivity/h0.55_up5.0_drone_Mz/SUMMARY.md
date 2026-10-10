# Paper-protocol CV — Mz (real)

862 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261010_s3_front_camera/sensitivity/h0.55_up5.0_drone_Mz --dataset /home/holetown/resource_aware_exploration/results/20261010_s3_front_camera/sensitivity/h0.55_up5.0_drone_Mz/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.2308 | 0.1766 | |
| resnet18 | 0.1727 | 0.1300 | 0.1628 |
