# Paper-protocol CV — Mz (synthetic)

493 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/locA_p15/drone_Mz --dataset /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/locA_p15/drone_Mz/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.6757 | 0.5573 | |
| resnet18 | 0.3408 | 0.2160 | 0.1180 |
| dinov2 | 0.4207 | 0.3253 | 0.1457 |
| dinov3 | 0.4195 | 0.3236 | 0.1453 |
