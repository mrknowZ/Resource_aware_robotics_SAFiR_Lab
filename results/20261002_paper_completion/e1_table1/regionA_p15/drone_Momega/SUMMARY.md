# Paper-protocol CV — Momega (synthetic)

1437 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/regionA_p15/drone_Momega --dataset /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/regionA_p15/drone_Momega/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.1410 | 0.1095 | |
| resnet18 | 0.0717 | 0.0462 | 0.0890 |
| dinov2 | 0.0876 | 0.0573 | 0.1087 |
| dinov3 | 0.0861 | 0.0563 | 0.1069 |
