# Paper-protocol CV — Momega (real)

887 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261013_fig3_distance/front_all_Momega --dataset /home/holetown/resource_aware_exploration/results/20261013_fig3_distance/front_all_Momega/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.0550 | 0.0454 | |
| resnet18 | 0.0301 | 0.0204 | 0.1268 |
