# Paper-protocol CV — Momega (synthetic)

482 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/locD_r7_p15/front_Momega --dataset /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/locD_r7_p15/front_Momega/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.1654 | 0.1350 | |
| resnet18 | 0.0419 | 0.0263 | 0.0646 |
| dinov2 | 0.0870 | 0.0661 | 0.1340 |
| dinov3 | 0.0823 | 0.0610 | 0.1267 |
