# Paper-protocol CV — Momega (synthetic)

1380 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/ACD_r7_p15/front_Momega --dataset /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/ACD_r7_p15/front_Momega/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.1565 | 0.1238 | |
| resnet18 | 0.0633 | 0.0429 | 0.0846 |
| dinov2 | 0.0997 | 0.0717 | 0.1332 |
| dinov3 | 0.0971 | 0.0692 | 0.1297 |
