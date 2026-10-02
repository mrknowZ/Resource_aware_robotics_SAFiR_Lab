# Paper-protocol CV — Mz (synthetic)

1437 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e3_blur/regionA_p15/d10 --dataset /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e3_blur/regionA_p15/d10/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.6758 | 0.5584 | |
| resnet18 | 0.3655 | 0.2408 | 0.1170 |
