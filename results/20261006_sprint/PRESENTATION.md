# SAFiR — concise research presentation (2026-10-06)

## 1. Question and scope

Can UAV imagery predict ground vibration and guide lower-vibration Husky routes? This presentation covers the current terrain/trajectory workstream. Resource-aware frontier exploration remains an original-plan goal.

## 2. Methods

- HERCULES paired nadir/front RGB, genuine simulated IMU labels; 1.5 m image patches every 0.3 m, label windows at least 2 s, Mz 1–15 Hz.
- 1,456 samples, 23 runs, A/C/D leave-one-location-out test folds; ResNet18, DINOv2 and DINOv3, three seeds each.
- Training-fold constant baseline; run-cluster bootstrap in saved E5 analysis.
- Survey depth and learned Mz maps feed an obstacle-masked fixed-goal planner. Same-session straight routes provide driven controls.

## 3. Image prediction (synthetic)

| Mz RMSE | Constant | ResNet18 | DINOv2 | DINOv3 |
|---|---:|---:|---:|---:|
| UAV | 0.701 | **0.403** | **0.417** | **0.407** |
| Front | 0.701 | 0.549 | 0.543 | 0.528 |

UAV wins on pooled Mz for all three models. DINO has no established advantage over ResNet18. Test locations are held out; validation patches overlap training runs.

## 4. Route result (simulation)

Same-session straight mean 18.49 Mz×m (n=2); ResNet18-map route 0.85 (n=3); DINOv3-map route 0.79 (n=3). Routes are ~18–20% longer. One layout and few independent drives; report as a demonstrated route effect, not a general policy estimate.

## 5. Trajectory outcomes and limits

- Label builder: 53 drives, 671 windows; targeted tests pass. Measured-pose geometry roughly matches surveyed area; some clearance errors exceed the proposed tolerance.
- Pre-drive time, speed, tilt, area and clearance predictors still need held-out drive-level evaluation. Multiobjective sweep is offline predicted only.
- Simulated shaft and traction wheel counters **FAIL** the pre-registered energy gate; battery Mp is unavailable in HERCULES. No energy-weighted claim.

## 6. Real Jackal and next gates

Asphalt and grass tables use one site per surface on separate dates. Grass-out Mz is +0.33 relative to asphalt at matched wheel speed, but site/day confounding prevents terrain-discrimination claims. Next: interleaved multisite human-driven data, aerial registration, independent ground speed; held-out outcome testing; corrected energy physics; matched multiobjective drives. Original frontier/resource-reserve phase remains open.

Evidence: [final report](FINAL_REPORT.md) and [reproduction package](REPRODUCE.md).
