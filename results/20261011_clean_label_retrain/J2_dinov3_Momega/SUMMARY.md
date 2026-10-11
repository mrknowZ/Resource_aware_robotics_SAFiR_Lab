# Paper-protocol CV — Momega (real)

897 tested samples, 1 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261011_clean_label_retrain/J2_dinov3_Momega --dataset /home/holetown/resource_aware_exploration/results/20261011_clean_label_retrain/J2_dinov3_Momega/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.0698 | 0.0562 | |
| dinov3 | 0.0320 | 0.0248 | 0.1233 |
