# Paper-protocol CV — Momega (real)

230 tested samples, 1 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261010_s3_front_camera/fused_r1_to_r2_Momega --dataset /home/holetown/resource_aware_exploration/results/20261010_s3_front_camera/fused_r1_to_r2_Momega/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.0963 | 0.0905 | |
| resnet18 | 0.0408 | 0.0338 | 0.1423 |
