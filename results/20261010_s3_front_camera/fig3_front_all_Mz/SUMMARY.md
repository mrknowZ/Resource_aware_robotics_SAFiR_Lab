# Paper-protocol CV — Mz (real)

885 tested samples, 5 folds, seeds [0], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261010_s3_front_camera/fig3_front_all_Mz --dataset /home/holetown/resource_aware_exploration/results/20261010_s3_front_camera/fig3_front_all_Mz/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.2306 | 0.1766 | |
| resnet18 | 0.1780 | 0.1305 | 0.1677 |
