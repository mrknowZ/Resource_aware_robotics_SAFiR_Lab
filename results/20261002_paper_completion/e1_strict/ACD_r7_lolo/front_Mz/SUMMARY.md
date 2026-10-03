# Paper-protocol CV — Mz (synthetic)

1380 tested samples, 3 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_strict/ACD_r7_lolo/front_Mz --dataset /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_strict/ACD_r7_lolo/front_Mz/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.7114 | 0.5997 | |
| resnet18 | 0.4967 | 0.3295 | 0.1710 |
| dinov2 | 0.4944 | 0.3695 | 0.1706 |
| dinov3 | 0.4831 | 0.3556 | 0.1668 |
