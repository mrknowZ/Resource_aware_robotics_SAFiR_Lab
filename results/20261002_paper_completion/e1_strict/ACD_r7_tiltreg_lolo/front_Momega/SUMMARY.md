# Paper-protocol CV — Momega (synthetic)

1443 tested samples, 3 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_strict/ACD_r7_tiltreg_lolo/front_Momega --dataset /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_strict/ACD_r7_tiltreg_lolo/front_Momega/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.1582 | 0.1246 | |
| resnet18 | 0.1171 | 0.0854 | 0.1577 |
| dinov2 | 0.1184 | 0.0895 | 0.1596 |
| dinov3 | 0.1143 | 0.0858 | 0.1541 |
