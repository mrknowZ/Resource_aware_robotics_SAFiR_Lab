# Paper-protocol CV — Momega (synthetic)

1443 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/ACD_r7_tiltreg_p15/front_Momega --dataset /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/ACD_r7_tiltreg_p15/front_Momega/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.1553 | 0.1224 | |
| resnet18 | 0.0630 | 0.0437 | 0.0838 |
| dinov2 | 0.0997 | 0.0721 | 0.1327 |
| dinov3 | 0.0969 | 0.0694 | 0.1290 |
