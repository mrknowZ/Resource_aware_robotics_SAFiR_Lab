# Paper-protocol CV — Mz (synthetic)

405 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/locC_p15/front_Mz --dataset /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/locC_p15/front_Mz/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.6909 | 0.5936 | |
| resnet18 | 0.3625 | 0.2628 | 0.1400 |
| dinov2 | 0.5470 | 0.4504 | 0.2111 |
| dinov3 | 0.5310 | 0.4254 | 0.2049 |
