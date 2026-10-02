# Paper-protocol CV — Mz (synthetic)

1437 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/regionA_p15/drone_Mz --dataset /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/regionA_p15/drone_Mz/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.6758 | 0.5584 | |
| resnet18 | 0.3780 | 0.2463 | 0.1209 |
| dinov2 | 0.4231 | 0.3015 | 0.1354 |
| dinov3 | 0.4155 | 0.2932 | 0.1329 |
