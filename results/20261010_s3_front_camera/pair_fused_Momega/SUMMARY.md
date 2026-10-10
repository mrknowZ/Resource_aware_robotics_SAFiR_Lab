# Paper-protocol CV — Momega (real)

885 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261010_s3_front_camera/pair_fused_Momega --dataset /home/holetown/resource_aware_exploration/results/20261010_s3_front_camera/pair_fused_Momega/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.0549 | 0.0453 | |
| resnet18 | 0.0301 | 0.0211 | 0.1245 |
