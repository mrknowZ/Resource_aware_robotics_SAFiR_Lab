# Project plan

Authority: [RESEARCH_SCOPE.md](RESEARCH_SCOPE.md). Immediate deliverable: a reproducible UAV-assisted terrain-prediction pipeline with a ResNet18 baseline and DINOv2/DINOv3 comparison. Original phase acceptance remains separate from development activity.

| Work package | Deliverable | Dependency / acceptance |
| --- | --- | --- |
| WP1: data readiness | Verified Jackal bag and stable HERCULES capture | Sensor/TF/time checks, calibration, actual rates, storage manifest; imagery availability documented |
| WP2: aligned dataset | Paired image patches and Mz/Momega labels | WP1; patch identity, pose projection, time alignment, valid frequency band, grouped splits; synthetic/real separation |
| WP3: paper baseline | Constant regressor and ResNet18 experiment | WP2; reproducible config, training-only normalization, held-out evaluation |
| WP4: DINO extension | Frozen DINOv2 and DINOv3 features + matched regression heads | Same WP2 splits/labels and comparable budgets; checkpoint and preprocessing pinned |
| WP5: map and route evaluation | Predicted terrain maps and offline route comparisons | Valid held-out predictions; uniform-cost comparison, coverage and invalid-region masks |
| WP6: field validation/report | Approved test evidence and limitations | Relevant simulation/offline and stationary checks, human motion approval, platform-specific comparison |

Work can progress independently where dependencies allow (D-013). Do not train before data validity, or deploy predictions as safe navigation before validation. Fine-tuning is optional after the frozen-feature comparison, not an immediate requirement.

Report per-metric RMSE/MAE in documented units and normalization, results by terrain/site, repeat-seed variability, extraction/training/inference time and available CPU/GPU/memory measurements. Keep synthetic and real results separate. Path metrics include length, predicted and measured terrain cost where valid, completion and interventions.

Nearest steps: import and validate the reported stationary field bag; resolve imagery/calibration and IMU-band compatibility; establish one bounded, reproducible synthetic capture once vehicle physics is valid. See ../status/CURRENT_STATUS.md for blockers. Scope alignment itself does not implement these packages or initiate training.
