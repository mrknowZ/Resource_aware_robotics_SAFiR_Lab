# Paper-protocol CV — Mz (synthetic)

482 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/locD_r7_p15/drone_Mz --dataset /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/locD_r7_p15/drone_Mz/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.7442 | 0.6276 | |
| resnet18 | 0.3561 | 0.2241 | 0.1271 |
| dinov2 | 0.4133 | 0.3064 | 0.1465 |
| dinov3 | 0.4064 | 0.3019 | 0.1443 |
