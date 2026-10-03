# Paper-protocol CV — Mp_sim (synthetic)

1379 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/ACD_r7_p15/drone_Mp_sim --dataset /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/ACD_r7_p15/drone_Mp_sim/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.3361 | 0.2898 | |
| resnet18 | 0.1305 | 0.0933 | 0.0913 |
| dinov2 | 0.2048 | 0.1620 | 0.1432 |
| dinov3 | 0.1957 | 0.1540 | 0.1368 |
