# Paper-protocol CV — Mz (synthetic)

1380 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/ACD_r7_p15/front_Mz --dataset /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/ACD_r7_p15/front_Mz/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.7083 | 0.5978 | |
| resnet18 | 0.3137 | 0.2028 | 0.1066 |
| dinov2 | 0.4436 | 0.3246 | 0.1508 |
| dinov3 | 0.4336 | 0.3117 | 0.1474 |
