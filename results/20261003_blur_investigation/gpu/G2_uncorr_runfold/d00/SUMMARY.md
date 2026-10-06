# Paper-protocol CV — Mz (synthetic)

1437 tested samples, 5 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261003_blur_investigation/gpu/G2_uncorr_runfold/d00 --dataset /home/holetown/resource_aware_exploration/results/20261003_blur_investigation/gpu/G2_uncorr_runfold/d00/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.6784 | 0.5603 | |
| resnet18 | 0.4321 | 0.3025 | 0.1406 |
