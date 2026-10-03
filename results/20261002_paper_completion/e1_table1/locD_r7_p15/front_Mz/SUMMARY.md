# Paper-protocol CV — Mz (synthetic)

482 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/locD_r7_p15/front_Mz --dataset /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/locD_r7_p15/front_Mz/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.7442 | 0.6276 | |
| resnet18 | 0.2200 | 0.1427 | 0.0782 |
| dinov2 | 0.3962 | 0.3135 | 0.1407 |
| dinov3 | 0.3748 | 0.2916 | 0.1330 |
