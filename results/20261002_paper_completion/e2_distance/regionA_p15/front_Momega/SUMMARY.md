# Paper-protocol CV — Momega (synthetic)

1637 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e2_distance/regionA_p15/front_Momega --dataset /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e2_distance/regionA_p15/front_Momega/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.1525 | 0.1176 | |
| resnet18 | 0.0592 | 0.0390 | 0.0729 |
| dinov2 | 0.0901 | 0.0606 | 0.1109 |
| dinov3 | 0.0883 | 0.0584 | 0.1087 |
