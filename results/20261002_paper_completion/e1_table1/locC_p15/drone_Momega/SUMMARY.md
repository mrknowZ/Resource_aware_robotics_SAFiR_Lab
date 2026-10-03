# Paper-protocol CV — Momega (synthetic)

405 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/locC_p15/drone_Momega --dataset /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/locC_p15/drone_Momega/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.1505 | 0.1182 | |
| resnet18 | 0.0865 | 0.0629 | 0.1271 |
| dinov2 | 0.1191 | 0.0889 | 0.1750 |
| dinov3 | 0.1177 | 0.0882 | 0.1730 |
