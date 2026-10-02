# Paper-protocol CV — Mz (synthetic)

1437 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/regionA_p15/front_Mz --dataset /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/regionA_p15/front_Mz/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.6758 | 0.5584 | |
| resnet18 | 0.2934 | 0.1870 | 0.0939 |
| dinov2 | 0.3901 | 0.2798 | 0.1248 |
| dinov3 | 0.3844 | 0.2683 | 0.1230 |
