# Paper-protocol CV — Momega (synthetic)

1501 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/regionA_p15_tiltreg/front_Momega --dataset /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/regionA_p15_tiltreg/front_Momega/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.1482 | 0.1142 | |
| resnet18 | 0.0530 | 0.0347 | 0.0657 |
| dinov2 | 0.0840 | 0.0565 | 0.1038 |
| dinov3 | 0.0842 | 0.0566 | 0.1040 |
