# Paper-protocol CV — Momega (synthetic)

1380 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/ACD_r7_p15/drone_Momega --dataset /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/ACD_r7_p15/drone_Momega/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.1565 | 0.1238 | |
| resnet18 | 0.0797 | 0.0522 | 0.1062 |
| dinov2 | 0.0985 | 0.0675 | 0.1314 |
| dinov3 | 0.0976 | 0.0675 | 0.1301 |
