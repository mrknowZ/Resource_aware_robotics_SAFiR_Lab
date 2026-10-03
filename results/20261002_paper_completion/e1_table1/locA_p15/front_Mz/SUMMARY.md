# Paper-protocol CV — Mz (synthetic)

493 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/locA_p15/front_Mz --dataset /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/locA_p15/front_Mz/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.6757 | 0.5573 | |
| resnet18 | 0.2687 | 0.1751 | 0.0931 |
| dinov2 | 0.4714 | 0.3820 | 0.1633 |
| dinov3 | 0.4369 | 0.3458 | 0.1515 |
