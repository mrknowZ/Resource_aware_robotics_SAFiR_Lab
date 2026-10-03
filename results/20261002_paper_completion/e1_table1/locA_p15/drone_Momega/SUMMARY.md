# Paper-protocol CV — Momega (synthetic)

493 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/locA_p15/drone_Momega --dataset /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/locA_p15/drone_Momega/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.1416 | 0.1086 | |
| resnet18 | 0.0657 | 0.0417 | 0.0897 |
| dinov2 | 0.0873 | 0.0628 | 0.1193 |
| dinov3 | 0.0877 | 0.0623 | 0.1198 |
