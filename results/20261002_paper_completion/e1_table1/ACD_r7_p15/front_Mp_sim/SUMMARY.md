# Paper-protocol CV — Mp_sim (synthetic)

1379 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/ACD_r7_p15/front_Mp_sim --dataset /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/ACD_r7_p15/front_Mp_sim/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.3361 | 0.2898 | |
| resnet18 | 0.1300 | 0.0938 | 0.0909 |
| dinov2 | 0.2419 | 0.2021 | 0.1691 |
| dinov3 | 0.2282 | 0.1885 | 0.1595 |
