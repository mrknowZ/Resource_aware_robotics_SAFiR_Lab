# Paper-protocol CV — Momega (synthetic)

482 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/locD_r7_p15/drone_Momega --dataset /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/locD_r7_p15/drone_Momega/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.1654 | 0.1350 | |
| resnet18 | 0.0689 | 0.0405 | 0.1063 |
| dinov2 | 0.0912 | 0.0656 | 0.1408 |
| dinov3 | 0.0897 | 0.0644 | 0.1386 |
