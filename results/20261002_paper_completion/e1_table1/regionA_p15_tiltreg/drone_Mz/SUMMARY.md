# Paper-protocol CV — Mz (synthetic)

1501 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/regionA_p15_tiltreg/drone_Mz --dataset /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/regionA_p15_tiltreg/drone_Mz/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.6947 | 0.5728 | |
| resnet18 | 0.3258 | 0.2091 | 0.1041 |
| dinov2 | 0.4003 | 0.2771 | 0.1279 |
| dinov3 | 0.3973 | 0.2715 | 0.1269 |
