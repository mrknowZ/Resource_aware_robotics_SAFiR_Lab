# Plan — the paper's remaining parts on REAL data: front camera (BEV), drone vs front, blur, Mp (2026-10-10)

Checklist that motivates this plan: `docs/plans/PAPER_CHECKLIST_REAL_DATA_2026-10-10.md`. Data: session 3 only (user
decision; no new session). Every training is preregistered in `results/20261008_jackal_s3_drone_patches/PROTOCOL.md`
before it runs. Nothing moves the robot.

## Phase 1 — label upgrades (no new data, starts now)
1. **Paper smoothing:** a discretised Gaussian N(0, 0.5²) over consecutive patch labels (0.5 patch steps), as in
   §III-C. Applied to Mz, Mω and Mp, added as a `--smooth-sigma-points` option to `build_trajectory_labels.py`
   (default off, so the old labels stay reproducible).
2. **Mp (energy):** the paper's Mp = ∫ battery I·V over the patch. We have it as `E_batt_J`.
   - Limit: battery power is logged at 1 Hz, against 10 Hz in the paper.
   - `E_motor_J` (50 Hz motor currents) is reported alongside as a second energy label.
3. **Straight-only variant:** drop patches with a heading change over 15° or turning, as in the paper.
4. Rebuild v4 = v3 patches + the new labels. The images and exclusions stay the same; only the labels change.

## Phase 2 — front camera (UGV) patches, paper §III-B. **Needs two things from the user** (see below)
1. Download the D435 colour frames from release `field-outdoor-s3-20261007` (3.8 GB, SHA-256 checked) into
   `datasets/field/20261007_jackal_outdoor_s3/`. Use only frames within the drone-video windows.
2. **Camera mount calibration (missing in the recording).** Either:
   - (a) the user measures the camera height above the ground, its forward/side offset from the robot centre, and its
     tilt; or
   - (b) Claude estimates them by matching front-camera images to the drone map at known robot poses (homography →
     extrinsics). Then a check: the projected drone-map features must land within ~5 cm.
3. **BEV projection** per frame: flat ground plus the IMU roll/pitch at the frame time (paper:
   C_T_G = C_T_R · R_T_G). The D435 intrinsics are recorded (fx 608, 640 × 480).
4. **Patches at the SAME centres as the drone patches.** Each centre is seen 1–10 m ahead of the robot, before the
   robot arrives. Keep only patches ≤ 5 m from the camera for the main comparison (paper). Store the distance.
5. **Checks:**
   - BEV patch vs drone patch of the same spot (image correlation);
   - contact sheets;
   - robot-free (the camera faces forward, so the robot is never in view);
   - people screen;
   - blur rule.

## Phase 3 — paired dataset and Table I (drone vs front), paper §IV-B
- Paired v5: only patches that have BOTH a drone view and a front-camera view, with identical labels and folds.
- Training: ResNet18, DINOv2 and DINOv3 × {drone, front} × {Mz, Mω, Mp}.
  - Area folds (strict).
  - The paper's 5-fold as well (reported with the known neighbour-leak caveat).
- **Table I:** RMSE per surface and overall, for front vs drone, with the % difference and block-bootstrap CIs.

## Phase 4 — ablations
- **Fig. 3:** front-camera error vs distance (1–10 m bins); the model is trained on all distances.
- **Fig. 4:** blur the drone patches vertically to simulate distance; train and test at each blur level
  (`scripts/blur_ablation.py` exists from the simulation).

## Phase 5 — maps and report
- Mz, Mω and Mp cost maps with routes (the paper's Fig. 5) from the deployment tools.
- `RESULTS.md` + figures in the paper's layout. The knowledge base, handoff and commit are updated.

## What the user needs to decide (before Phase 2)
1. OK to download 3.8 GB of colour frames (disk goes from ~11 GB to ~7 GB free)?
2. Camera mount: measure it (height, forward/side offset, tilt), or let Claude calibrate from the drone map?
3. Run Phase 1 trainings now (≈ 1–2 h GPU), or only after the front-camera data is ready (all together)?

## Honest expectations
- The D435 is 640 × 480, so a 1.5 m patch at 5 m is only ~30–60 pixels high. The front camera is expected to be
  worse than the drone, which is what the paper reports.
- Phase 3 can show the paper's main effect (drone better than front camera) even though neither beats surface type.
- Mp at 1 Hz is coarse. If its label variance within a surface is tiny, it is reported as such.
