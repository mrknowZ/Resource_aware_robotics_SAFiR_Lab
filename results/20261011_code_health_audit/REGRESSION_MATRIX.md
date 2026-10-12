# Scientific regression matrix

Golden inputs and 88 SHA-256 hashes: golden_before.json / golden_after.json. All 88 unchanged; all recomputed check values identical before/after. No model retraining, dataset rewrite or full image recut.

| Component | Reference artifact | Expected | Observed before | Observed after | Tolerance | Status |
|---|---|---|---|---|---|---|
| Camera | results/20261010_s3_front_camera/camera_calibration_used.json | Legacy four-axis pose formula | Exact parity | Exact parity | Exact | PASS algebra; full recut NOT RUN |
| Mz | results/20261011_outcome_labels/s1/s1_patch_1p5m.csv first raw window + real IMU | 0.20759 rounded | 0.20758533925745615 | Same | 1e-5 | PASS |
| Evaluation | pair_drone_Mz/fold_*/*_ev/predictions.json | Saved summary RMSE/MAE, constant | 3 models × 3 seeds, 885 each | Identical | 1e-12 | PASS |
| LiDAR | results/20261011_lidar_baseline/lidar_features_s1.csv first patch | 16 scans / 5,657 points, seven features | Matches saved row | Identical | 1e-10 | PASS |
| UAV/front | datasets/20261010_jackal_s3_pair_{drone,front}/dataset.json | IDs, Mz, run/site/split identical | 885 pairs | 885 same pairs | Exact | PASS |
| Splits | pair_drone_Mz/folds.json | Disjoint train/val/test keys | Disjoint | Unchanged | Exact | PASS keys; spatial footprint independence NOT certified |
| Planner | results/20261010_s3_deployment/r1_Mz/costmap.npz + routes_summary.json | Shortest 173.90 m; least-cost 176.83 m | HEAD-source replay matches | Cell-identical replay | Exact path hashes; saved rounded metrics exact | PASS offline only |
| Cost-map | Same map | 918 × 466, 0.25 m, local odometry | Preserved | Preserved | SHA-256 | PASS |
| Bootstrap groups | paired manifests/folds | Group identity preserved | Saved group IDs | Same | Exact hashes | PASS identity; CI values not rerun |

Raw Mz label variance over 1,427 saved s1 patches: SD 0.18432511854071076. Baseline comparison read explicitly: saved constant RMSE 0.230615537818083; ResNet18 mean-seed RMSE 0.17195812967590499. These are within-area grouped results, not independent-site superiority. Planner replay uses recorded endpoints and source-default distance weight 0.2; missing weight provenance is disclosed in planner_replay.json.
