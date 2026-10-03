# Paper-protocol CV — Mz (synthetic)

1443 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/ACD_r7_tiltreg_p15/front_Mz --dataset /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/ACD_r7_tiltreg_p15/front_Mz/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.7061 | 0.5934 | |
| resnet18 | 0.3204 | 0.2076 | 0.1089 |
| dinov2 | 0.4436 | 0.3231 | 0.1508 |
| dinov3 | 0.4337 | 0.3103 | 0.1474 |
