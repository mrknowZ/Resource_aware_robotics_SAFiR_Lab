# Fortin et al. (arXiv 2409.18253) — what the paper does vs what we have (2026-10-10)

Source: `literature/README_FORTIN_PAPER_TEXT_AND_MODEL_IO.md` (full paper text). Status is given for **REAL Jackal
data** (session 3) and for the earlier **simulation** reproduction (Husky, HERCULES).

Legend: ✅ done · ⚠️ done differently or partly · ❌ missing.

## A. Data collection (paper §III-A)
| # | Paper | Real Jackal | Simulation |
|---|---|---|---|
| A1 | UGV front camera images (ZED X, 5 Hz) | ⚠️ D435 colour 30 Hz + depth recorded; **not used**; images still in the GitHub release | ✅ |
| A2 | Drone ~10 m above the robot, 4K 30 fps, gimbal straight down | ⚠️ DJI Mini 5 Pro, 4K 48 fps, ~10–15 m; mostly −70° oblique (rectified) | ✅ |
| A3 | IMU 100 Hz | ⚠️ 50 Hz (limits the band to 1–20 Hz) | ✅ |
| A4 | Battery power 10 Hz | ⚠️ 1 Hz MCU power + 50 Hz motor currents | ❌ no valid power in sim |
| A5 | RTK GNSS (cm) for patch positions | ❌ standalone GNSS (metres); we use wheel odometry + the robot seen in the video | n/a (sim pose) |
| A6 | ArUco marker on the robot (scale, heading) | ⚠️ robot detected from its yellow bumpers; scale from odometry fit | ✅ |
| A7 | Drone synced from the video frame where the robot starts | ✅ better: aligned from the robot's turns, checked on every frame | ✅ |
| A8 | Constant speed 1.5 m/s | ❌ 0.53 m/s only | ⚠️ |
| A9 | ~2.8 km, 45 min, 7 536 patches, 5 terrain types | ⚠️ ~470 m with video, 952 verified patches, 5 surfaces, 1 day | ✅ |

## B. Patch extraction (§III-B)
| # | Paper | Real | Sim |
|---|---|---|---|
| B1 | 1.5 m × 1.5 m patches every 0.3 m along the path | ✅ | ✅ |
| B2 | Drone patches aligned to the robot heading | ✅ | ✅ |
| B3 | **Front camera → bird's-eye view patches** (flat ground, chessboard extrinsic calibration, IMU roll/pitch), patches ≤ 5 m from the camera | ❌ **missing**: needs camera mount calibration (not in the robot URDF) and the image download | ✅ |
| B4 | **Same patch locations for drone and front camera** (paired dataset) | ❌ | ✅ |
| B5 | Only straight driving kept (wheel odometry) | ⚠️ turns flagged but kept; stops/jerks removed | ✅ |
| B6 | All views of a patch kept; one sampled per training step | ✅ | ✅ |

## C. Labels (§III-C)
| # | Paper | Real | Sim |
|---|---|---|---|
| C1 | Mz = ln(1 + Welch band power 1–30 Hz of a_z) over the time to cross one robot length | ⚠️ 1–20 Hz (50 Hz IMU), window = time to cross the 1.5 m patch | ⚠️ 1–15 Hz |
| C2 | Mω = norm of roll and pitch rates | ✅ | ✅ |
| C3 | **Mp = ∫ battery I·V over the patch** | ⚠️ computed (`E_batt_J`, `E_motor_J`) but **never trained** | ❌ |
| C4 | **Gaussian smoothing N(0, 0.5²) of every metric** | ❌ **missing** (`smooth=False` in `build_trajectory_labels.py`) | ✅ |

## D. Model and training (§III-D, §IV-A)
| # | Paper | Real | Sim |
|---|---|---|---|
| D1 | ResNet18 + 3-layer head, sigmoid, one metric per network | ✅ | ✅ |
| D2 | Batch 256, lr 5e-5, 256 px input, min-max labels on the training set | ✅ (`paper_protocol_cv.py`) | ✅ |
| D3 | 5-fold CV, 90/10 train/validation | ✅ plus stricter spatial blocks (the paper's random folds leak neighbouring patches; we showed this in sim) | ✅ |
| D4 | DINOv2/DINOv3 comparison (our extension) | ✅ | ✅ |

## E. Experiments (§IV)
| # | Paper | Real | Sim |
|---|---|---|---|
| E1 | **Table I: drone vs front-camera RMSE per terrain, for Mz, Mω, Mp** | ⚠️ drone only, Mz and Mω only; **no front camera, no Mp** | ✅ (Mz, Mω) |
| E2 | **Fig. 3: error vs patch distance from the front camera (1–10 m)** | ❌ needs front-camera patches | ✅ |
| E3 | **Fig. 4: blur the drone patches to simulate distance** | ❌ (easy, needs no new data) | ✅ |
| E4 | **Fig. 5: drone survey of an unseen area → cost maps (Mz, Mω, Mp) → Dijkstra paths → drive baseline vs optimised path** | ⚠️ maps + paths prepared (Mz only); **not driven**; no unseen area; no RTK | ✅ driven in sim |
| E5 | Real-time inference on a Jetson | ❌ (not needed for the offline study) | ❌ |

## F. Paper's "future work" (§V) — optional extensions
| # | Item | Status |
|---|---|---|
| F1 | Elevation from photogrammetry as an extra input layer | ❌ (possible from the drone video) |
| F2 | Thermal imaging (snow) | ❌ out of scope |

## What is missing, in order of importance
1. **Front-camera (UGV) patches and the drone-vs-front comparison (B3, B4, E1, E2).** This is the paper's main result.
   - Needs: the 3.8 GB colour-frame download, plus the depth stream for the ground plane.
   - Needs the D435 mount pose (measure it, or calibrate it with a chessboard or from the depth ground plane).
   - Then: bird's-eye-view projection with IMU roll and pitch, and patches at the same locations as the drone patches.
2. **Label smoothing N(0, 0.5²) (C4).** A one-line change, then rebuild the labels and retrain.
3. **Train Mp on real data (C3, E1).** The energy labels already exist.
4. **Blur ablation, Fig. 4 (E3).** Uses the existing drone patches.
5. **Straight-only filter as in the paper (B5)**, run as a variant.
6. **Real driven demonstration (E4).** Supervised drive of the baseline vs the optimised route, Mω and Mp maps too.
7. **Not fixable without new data:** speed 1.5 m/s (A8), RTK (A5), 100 Hz IMU for the 1–30 Hz band (A3), more terrain and
   area (A9).
