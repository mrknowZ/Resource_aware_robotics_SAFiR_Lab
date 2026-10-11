# Paper-protocol CV — Mz (synthetic)

1501 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e3_blur/regionA_p15_tiltreg/d09 --dataset /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e3_blur/regionA_p15_tiltreg/d09/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.6947 | 0.5728 | |
| resnet18 | 0.3036 | 0.1931 | 0.0970 |
