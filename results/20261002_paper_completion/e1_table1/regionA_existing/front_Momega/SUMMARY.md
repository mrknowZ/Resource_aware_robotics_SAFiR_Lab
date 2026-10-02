# Paper-protocol CV — Momega (synthetic)

888 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/regionA_existing/front_Momega --dataset /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/regionA_existing/front_Momega/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.1317 | 0.1031 | |
| resnet18 | 0.0672 | 0.0419 | 0.0996 |
| dinov2 | 0.0739 | 0.0499 | 0.1095 |
| dinov3 | 0.0700 | 0.0464 | 0.1036 |
