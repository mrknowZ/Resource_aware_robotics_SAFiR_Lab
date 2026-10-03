# Paper-protocol CV — Mz (synthetic)

1501 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/regionA_p15_tiltreg/front_Mz --dataset /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/regionA_p15_tiltreg/front_Mz/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.6947 | 0.5728 | |
| resnet18 | 0.2786 | 0.1757 | 0.0890 |
| dinov2 | 0.3906 | 0.2782 | 0.1248 |
| dinov3 | 0.3875 | 0.2707 | 0.1238 |
