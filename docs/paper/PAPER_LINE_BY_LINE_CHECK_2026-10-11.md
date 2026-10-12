# Fortin et al. (arXiv 2409.18253v2) vs this project — line-by-line check (2026-10-11)

Source of the paper text: `results/20261005_week08_presentation/paper_fig/fortin2024.pdf` (pdftotext, all 7 pages).
Source of our side: the code and result files named in each row. ✅ = same as paper, 🟡 = done but different,
❌ = not done / not reproduced.

**Verdict: the paper is PARTLY implemented on real data.** The pipeline (labels, patches, ResNet18 training, cost map,
Dijkstra) is built and runs. The paper's main claim (drone 21.37 % better than the robot camera) is NOT reproduced
on our data. Mp is NOT implemented as the paper defines it. The real-world demo (drive the planned path) is NOT done.

## Section III-A Data collection

| Paper says | We have | Status |
|---|---|---|
| Clearpath Warthog (half-ton) | Clearpath Jackal j100_0751 | 🟡 different robot |
| Aruco marker on the robot to find it in drone images | No marker; robot found in the video by tracking, checked per frame (~2 cm) `results/20261009_s3_verification/VERIFICATION.md` | 🟡 different method, verified |
| RTK GNSS (Emlid Reach M2) | No RTK; GPS ±5–13 m; positions from wheel odometry + drone tracking | ❌ |
| ZED X stereo 5 Hz | RealSense D435 ~30 Hz | 🟡 |
| Xsens IMU 100 Hz | Jackal IMU ~50 Hz | 🟡 (limits Mz band, see III-C) |
| Battery power 10 Hz | MCU power topic **1 Hz**; motor-driver currents 50 Hz | 🟡 |
| DJI Mavic 3E hovering ~10 m, 4K 30 fps | DJI drone, session 3 only, following the robot | 🟡 one day only |
| PTP inside robot; drone synced by hand (frame where robot starts) | Robot clock; drone clock fitted from the robot's turns | ✅ (better than paper) |
| Constant speed 1.5 m/s | Joystick, ~0.54 m/s, not constant | ❌ |
| 2.8 km, 7536 patches, forest, 5 terrain types incl. high vegetation | Campus, 3 sessions on the same ground; 885 paired drone+front patches (s3); no tall vegetation | ❌ smaller, no high vegetation |

## III-B Patch extraction

| Paper | Ours | Status |
|---|---|---|
| Front image → BEV, locally flat ground, chessboard calibration + per-frame IMU roll/pitch (Madgwick) | BEV with `front_camera_model`; mount estimated (first by eye, now from the depth ground plane 0.452 m, 3.7° up); no chessboard | 🟡 mount never measured |
| Drone images rectified, constant GSD from marker perimeter (1.4 m) | Rectified to nadir; scale from telemetry/robot size | 🟡 |
| Drop timestamps where the robot was not going straight | `build_drone_patch_dataset.py --drop-turning` | ✅ |
| Points every 0.3 m from RTK, patches 1.5 × 1.5 m | 0.3 m / 1.5 m, along wheel odometry | ✅ size and step; 🟡 positions from odometry |
| Multiple views per patch, one sampled at random per training step | `paper_protocol_cv.py` (multi-view, random view) | ✅ |

## III-C Labels

| Paper | Ours (`scripts/field/build_trajectory_labels.py`, `ml/terrain_costs/labels.py`) | Status |
|---|---|---|
| Mz = ln(1 + ∫ Welch PSD of a_z, 1–30 Hz) | ln(1 + band power), **1–20 Hz** (50 Hz IMU: 30 Hz is above Nyquist 25 Hz) | 🟡 forced by the sensor |
| Window W = time to cover one patch length (2α) | same | ✅ |
| Mω from roll/pitch rates (ωx, ωy) | mean of √(ωx² + ωy²) over the window | ✅ (norm, as we read eq. 3) |
| **Mp = Σ I_b·V_b·Δt, MAIN BATTERY current × voltage, 10 Hz** | Trained target is **E_motor_J = ∫ V_batt·(I_left + I_right) dt** (motor-driver currents only, 50 Hz). The battery version E_batt_J exists (1 Hz) but was NOT used as the model target. Energy audit: absolute battery scale NOT validated (∫I dt is 2.1–3.4× the BMS charge drop) `results/20261011_energy_audit/` | ❌ **Mp not implemented as defined; a motor-energy proxy was used.** In simulation Mp was not measurable at all (`Mp_sim` proxy). |
| Gaussian N(0, 0.5²) smoothing of labels | `--smooth-sigma-points` (labels_smooth05) | ✅ |

## III-D / IV-A Predictor and training

| Paper | Ours (`scripts/paper_protocol_cv.py`) | Status |
|---|---|---|
| ResNet18 + 3-layer FC, sigmoid, min-max labels | ResNet18 ImageNet init + 512-256-64-1 + sigmoid, min-max on the training split | ✅ |
| Batch 256, lr 5e-5, 256×256 input, min-max image normalisation | Batch 256, Adam, lr 5e-5, 256×256; ImageNet mean/std normalisation | ✅ / 🟡 image normalisation |
| 5-fold CV, 90/10 train/val, **random** split | 5-fold, 90/10, **spatial blocks** (random patch splits leak, shown in sim) | 🟡 deliberately stricter |
| Epochs not stated | fixed epochs, best-val checkpoint | — |
| Inference: sliding window, overlapping patches, average per pixel | patch grid, 4 headings, averaged per cell `real_costmap_routes.py` | ✅ |
| Network on Jetson Orin AGX for the real demo | desktop GPU, offline | ❌ |
| (Not in paper) DINOv2 / DINOv3 | added; no advantage over ResNet18 | extension |

## IV-B Results

| Paper | Ours (`results/20261010_s3_front_camera/TABLE1.md`) | Status |
|---|---|---|
| Table I: drone 21.37 % better on all metrics; 37.35 % in high vegetation | Mz whole: +1.6 % [−16.2, +13.3] (no reliable difference); Mω −7.3 % (no difference); energy −6.7 % (**front camera better**); no high vegetation in our data | ❌ **NOT reproduced** |
| UGV patches ≤ 5 m from the camera | 2–5 m | ✅ |
| Fig. 3: front-camera error grows with distance | 0.171 (2–3 m) → 0.186 (6–7 m) → higher | ✅ trend reproduced |
| Fig. 4: blurring drone patches raises error | 0.172 → higher, mostly monotonic | ✅ mostly |
| Prediction range limited to ~6 m | not tested at that claim level | — |

## IV-C Real-world demonstration (Fig. 5)

| Paper | Ours | Status |
|---|---|---|
| Drone surveys an **unseen** area (campus, not in training) | Cost maps from the session-3 mosaic = the same ground the model trained on | ❌ not unseen |
| RTK localisation of the drone | none | ❌ |
| Cost map per metric (Mz, Mω, Mp) + Dijkstra paths | Mz, Mω, E_motor_J maps + Dijkstra `results/20261010_s3_deployment/` | ✅ (with E_motor_J instead of Mp) |
| Robot DRIVES baseline and Mz-optimal path; baseline struggles, optimal is smooth | Not driven on the real robot; only in simulation (12/12) | ❌ |

## What must be done to call it "implemented"

1. Mp as defined: battery I·V integrated over the patch window (E_batt_J) as a training target, with the battery
   scale validated (BMS % / voltage at start-end, or wall Wh meter).
2. Real-world demo: fly an unseen area, build the maps, drive baseline vs Mz path, measure Mz/energy.
3. Table I again with a measured camera mount and, if possible, high vegetation.
