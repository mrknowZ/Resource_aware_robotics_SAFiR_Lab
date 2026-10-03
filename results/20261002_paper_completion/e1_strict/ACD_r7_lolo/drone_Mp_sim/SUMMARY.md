# Paper-protocol CV — Mp_sim (synthetic)

1379 tested samples, 3 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_strict/ACD_r7_lolo/drone_Mp_sim --dataset /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_strict/ACD_r7_lolo/drone_Mp_sim/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.4040 | 0.3564 | |
| resnet18 | 0.4727 | 0.4118 | 0.3741 |
| dinov2 | 0.4672 | 0.4076 | 0.3655 |
| dinov3 | 0.4464 | 0.3882 | 0.3531 |
