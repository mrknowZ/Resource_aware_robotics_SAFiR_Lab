# Paper-protocol CV — Momega (synthetic)

1437 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/regionA_p15/front_Momega --dataset /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/regionA_p15/front_Momega/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.1410 | 0.1095 | |
| resnet18 | 0.0576 | 0.0379 | 0.0719 |
| dinov2 | 0.0813 | 0.0553 | 0.1009 |
| dinov3 | 0.0808 | 0.0544 | 0.1002 |
