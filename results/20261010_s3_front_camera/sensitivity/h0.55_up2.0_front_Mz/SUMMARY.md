# Paper-protocol CV — Mz (real)

887 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261010_s3_front_camera/sensitivity/h0.55_up2.0_front_Mz --dataset /home/holetown/resource_aware_exploration/results/20261010_s3_front_camera/sensitivity/h0.55_up2.0_front_Mz/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.2307 | 0.1767 | |
| resnet18 | 0.1740 | 0.1257 | 0.1631 |
