# Paper-protocol CV — Momega (synthetic)

493 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/locA_p15/front_Momega --dataset /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/locA_p15/front_Momega/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.1416 | 0.1086 | |
| resnet18 | 0.0519 | 0.0333 | 0.0709 |
| dinov2 | 0.0983 | 0.0748 | 0.1342 |
| dinov3 | 0.0903 | 0.0669 | 0.1232 |
