# Paper-protocol CV — Mz (synthetic)

1443 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/ACD_r7_tiltreg_p15/drone_Mz --dataset /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/ACD_r7_tiltreg_p15/drone_Mz/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.7061 | 0.5934 | |
| resnet18 | 0.3740 | 0.2415 | 0.1271 |
| dinov2 | 0.4324 | 0.2961 | 0.1470 |
| dinov3 | 0.4245 | 0.2924 | 0.1443 |
