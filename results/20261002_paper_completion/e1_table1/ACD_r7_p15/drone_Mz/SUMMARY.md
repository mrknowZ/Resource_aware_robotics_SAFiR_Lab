# Paper-protocol CV — Mz (synthetic)

1380 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/ACD_r7_p15/drone_Mz --dataset /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/ACD_r7_p15/drone_Mz/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.7083 | 0.5978 | |
| resnet18 | 0.3942 | 0.2527 | 0.1339 |
| dinov2 | 0.4502 | 0.3052 | 0.1529 |
| dinov3 | 0.4487 | 0.3066 | 0.1524 |
