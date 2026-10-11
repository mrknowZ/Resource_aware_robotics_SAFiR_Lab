# Paper-protocol CV — Momega (real)

571 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261011_clean_label_retrain/J1_resnet18_Momega --dataset /home/holetown/resource_aware_exploration/results/20261011_clean_label_retrain/J1_resnet18_Momega/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.0528 | 0.0428 | |
| resnet18 | 0.0231 | 0.0154 | 0.0999 |
