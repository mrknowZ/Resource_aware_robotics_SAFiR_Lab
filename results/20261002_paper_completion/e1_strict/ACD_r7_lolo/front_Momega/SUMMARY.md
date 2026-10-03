# Paper-protocol CV — Momega (synthetic)

1380 tested samples, 3 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_strict/ACD_r7_lolo/front_Momega --dataset /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_strict/ACD_r7_lolo/front_Momega/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.1599 | 0.1266 | |
| resnet18 | 0.1187 | 0.0868 | 0.1598 |
| dinov2 | 0.1186 | 0.0894 | 0.1598 |
| dinov3 | 0.1147 | 0.0859 | 0.1545 |
