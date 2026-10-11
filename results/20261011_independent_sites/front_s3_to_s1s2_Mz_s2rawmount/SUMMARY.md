# Paper-protocol CV — Mz (real)

1233 tested samples, 1 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261011_independent_sites/front_s3_to_s1s2_Mz_s2rawmount --dataset /home/holetown/resource_aware_exploration/results/20261011_independent_sites/front_s3_to_s1s2_Mz_s2rawmount/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.2462 | 0.2109 | |
| resnet18 | 0.2394 | 0.2012 | 0.2228 |
| dinov2 | 0.2300 | 0.1931 | 0.2140 |
| dinov3 | 0.2231 | 0.1863 | 0.2076 |
