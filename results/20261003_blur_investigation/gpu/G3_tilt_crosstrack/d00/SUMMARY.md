# Paper-protocol CV — Mz (synthetic)

552 tested samples, 1 folds, seeds [0, 1, 2], 100 epochs. Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20261003_blur_investigation/gpu/G3_tilt_crosstrack/d00 --dataset /home/holetown/resource_aware_exploration/results/20261003_blur_investigation/gpu/G3_tilt_crosstrack/d00/cluster_map.json

| model | RMSE | MAE | RMSE (fold-normalised) |
|---|---|---|---|
| constant (train mean) | 0.6718 | 0.5501 | |
| resnet18 | 0.4574 | 0.3233 | 0.1585 |
