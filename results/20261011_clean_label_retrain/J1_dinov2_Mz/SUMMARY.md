# Paper-protocol CV — Mz (real)

571 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261011_clean_label_retrain/J1_dinov2_Mz --dataset /home/holetown/resource_aware_exploration/results/20261011_clean_label_retrain/J1_dinov2_Mz/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.2414 | 0.1936 | |
| dinov2 | 0.2181 | 0.1628 | 0.1794 |
