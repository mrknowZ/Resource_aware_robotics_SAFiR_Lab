# Paper-protocol CV — Momega (synthetic)

1443 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/ACD_r7_tiltreg_p15/drone_Momega --dataset /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/ACD_r7_tiltreg_p15/drone_Momega/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.1553 | 0.1224 | |
| resnet18 | 0.0738 | 0.0495 | 0.0985 |
| dinov2 | 0.0928 | 0.0647 | 0.1237 |
| dinov3 | 0.0915 | 0.0641 | 0.1220 |
