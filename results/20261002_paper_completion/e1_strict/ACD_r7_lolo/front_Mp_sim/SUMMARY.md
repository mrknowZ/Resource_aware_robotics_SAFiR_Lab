# Paper-protocol CV — Mp_sim (synthetic)

1379 tested samples, 3 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_strict/ACD_r7_lolo/front_Mp_sim --dataset /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_strict/ACD_r7_lolo/front_Mp_sim/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.4040 | 0.3564 | |
| resnet18 | 0.4564 | 0.3889 | 0.3585 |
| dinov2 | 0.4476 | 0.3896 | 0.3480 |
| dinov3 | 0.4410 | 0.3807 | 0.3435 |
