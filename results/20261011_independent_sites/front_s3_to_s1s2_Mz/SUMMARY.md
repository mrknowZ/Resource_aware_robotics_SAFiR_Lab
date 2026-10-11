# Paper-protocol CV — Mz (real)

1365 tested samples, 1 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261011_independent_sites/front_s3_to_s1s2_Mz --dataset /home/holetown/resource_aware_exploration/results/20261011_independent_sites/front_s3_to_s1s2_Mz/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.2430 | 0.2049 | |
| resnet18 | 0.2366 | 0.1966 | 0.2202 |
| dinov2 | 0.2222 | 0.1846 | 0.2068 |
| dinov3 | 0.2170 | 0.1800 | 0.2019 |
