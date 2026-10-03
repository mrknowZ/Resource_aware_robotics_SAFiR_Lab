# Paper-protocol CV — Momega (synthetic)

405 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/locC_p15/front_Momega --dataset /home/holetown/resource_aware_exploration/results/20261002_paper_completion/e1_table1/locC_p15/front_Momega/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.1505 | 0.1182 | |
| resnet18 | 0.0754 | 0.0540 | 0.1106 |
| dinov2 | 0.1221 | 0.0937 | 0.1793 |
| dinov3 | 0.1181 | 0.0899 | 0.1735 |
