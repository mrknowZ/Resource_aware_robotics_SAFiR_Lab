# Paper-protocol CV — Mz (synthetic)

1637 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e2_distance/regionA_p15/front_Mz --dataset /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e2_distance/regionA_p15/front_Mz/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.7038 | 0.5806 | |
| resnet18 | 0.3027 | 0.1933 | 0.0983 |
| dinov2 | 0.4144 | 0.2993 | 0.1346 |
| dinov3 | 0.4036 | 0.2822 | 0.1311 |
