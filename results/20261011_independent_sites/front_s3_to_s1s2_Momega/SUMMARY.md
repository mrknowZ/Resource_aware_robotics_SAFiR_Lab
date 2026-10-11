# Paper-protocol CV — Momega (real)

1365 tested samples, 1 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261011_independent_sites/front_s3_to_s1s2_Momega --dataset /home/holetown/resource_aware_exploration/results/20261011_independent_sites/front_s3_to_s1s2_Momega/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.0811 | 0.0660 | |
| resnet18 | 0.0514 | 0.0425 | 0.1790 |
| dinov2 | 0.0455 | 0.0361 | 0.1585 |
| dinov3 | 0.0424 | 0.0324 | 0.1478 |
