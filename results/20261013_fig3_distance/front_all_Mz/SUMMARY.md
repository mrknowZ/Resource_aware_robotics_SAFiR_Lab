# Paper-protocol CV — Mz (real)

887 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261013_fig3_distance/front_all_Mz --dataset /home/holetown/resource_aware_exploration/results/20261013_fig3_distance/front_all_Mz/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.2304 | 0.1762 | |
| resnet18 | 0.1758 | 0.1316 | 0.1629 |
