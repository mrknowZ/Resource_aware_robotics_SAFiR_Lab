# UAV-Assisted Self-Supervised Terrain Awareness for Off-Road Navigation

**Status: primary target paper.** This is the method this project reproduces, extended with a DINOv2/DINOv3 comparison. See `docs/plans/RESEARCH_SCOPE.md` for the authoritative current scope and `docs/status/M1_M3_EXECUTION.md` for the exact deviations this project's implementation makes from the method below.

## Citation

Jean-Michel Fortin, Olivier Gamache, William Fecteau, Effie Daum, William Larrivée-Hardy, François Pomerleau, Philippe Giguère. **"UAV-Assisted Self-Supervised Terrain Awareness for Off-Road Navigation."** ICRA 2025 (submitted). arXiv:2409.18253. https://arxiv.org/abs/2409.18253

## Method summary

A UAV hovers ahead of a ground vehicle, capturing nadir (straight-down) RGB imagery of the terrain the ground vehicle is about to cross. The ground vehicle's own IMU provides three self-supervised, label-free terrain-cost signals as it actually drives that stretch:

- **Mz** — a vertical-vibration cost, computed as the log band-power (1–30 Hz) of a Welch power-spectral-density estimate of vertical acceleration.
- **Momega** — a bumpiness cost, the magnitude of roll/pitch angular velocity over the same travel window.
- **Mp** — an energy/power cost, from measured battery voltage × current (not reproduced in this project — no measured current/voltage source exists here; see `docs/plans/RESEARCH_SCOPE.md`).

Each aerial patch is spatially and temporally aligned to the ground stretch it depicts (patch size and the label integration window `alpha` are derived from the vehicle's achieved speed), and a ResNet18 is trained to regress each cost directly from the aerial patch — no human ever labels terrain type. The trained model then produces a terrain-cost *map* over ground the vehicle has not yet reached, purely from aerial imagery, enabling path planning that avoids costly terrain before the vehicle ever drives it.

**Reported result:** aerial imagery improves terrain-property prediction by 21.37% over a ground-only baseline across their whole dataset, and 37.35% in high-vegetation terrain specifically. Validated on 2.8 km of collected off-road data with real path planning and execution.

## Why this project targets it

It is the only reviewed method here that uses a UAV to give the ground vehicle a genuine look **beyond its own sensing horizon** — the aerial patch is of terrain the robot has not physically reached. That is the property this project's broader resource-aware exploration goal depends on: a robot cannot plan efficiently around terrain it cannot yet perceive from the ground.

## This project's deviations from the paper (recorded, not silent)

Per `docs/status/M1_M3_EXECUTION.md`: a 512→256→64→1 regression head (paper's exact head is unspecified in the reviewed sections), per-image min-max normalization rather than the paper's fold scheme, site-held-out train/val/test splits, nearest-single-aerial-view association rather than multi-view fusion, precomputed planar homographies rather than full photogrammetric calibration, and — per the user's explicit direction (D-015, `docs/status/DECISIONS.md`) — DINOv2 and DINOv3 frozen features evaluated alongside the paper's ResNet18 baseline, not as a replacement for it.

## Exact method details (extracted directly from the full paper, now in this folder as `UAV-assited-paper.pdf`)

- **Patch geometry:** 1.5 m × 1.5 m ground patches (roughly the robot's own footprint), sampled every 30 cm along the traversed path from RTK localization. Manually-driven / non-straight segments are filtered out using wheel odometry before sampling.
- **Aerial-to-ground correspondence:** an ArUco marker of known perimeter (1.4 m) on the robot gives scale and heading alignment between the UAV's aerial image and the robot's onboard BEV-projected image, so the same ground patch can be extracted from both views independently.
- **Repeat views:** the same terrain patch is often seen more than once; all views accumulate in one folder and one is randomly sampled per training step (implicit viewpoint-invariance augmentation) — this project's pipeline currently uses nearest-single-view instead (a recorded deviation, not an oversight).
- **Predictor:** ResNet18 backbone + a three-layer fully-connected head, one network per metric, single scalar output, sigmoid activation, trained against min-max-normalized labels (matches this project's own normalization choice).
- **Training:** batch size 256, learning rate 5×10⁻⁵, Nvidia RTX-3090, input patches resized to 256×256 px. 5-fold cross-validation, 90/10 train/validation split (not a hard site-holdout — this project's site-held-out split, per `docs/plans/RESEARCH_SCOPE.md`, is a deliberate deviation for a stronger generalization test, not a replication of their fold design).
- **Inference / map construction:** a sliding, overlapping window of patches over the full BEV/aerial image, predictions averaged per pixel to build the final smoothed terrain-property map.
- **Deployment:** trained on an RTX-3090, deployed on an Nvidia Jetson Orin AGX for the real-world robot experiment.

## Remaining open items for a deeper review

- Their exact IMU sampling rate and hardware, to compare against this project's field-Jackal 50 Hz constraint (see `docs/plans/RESEARCH_SCOPE.md`'s "Immediate evidence gaps").
- The full quantitative results table (per-terrain-type Mz/Mω/Mp comparison, UGV-view vs. UAV-view) — partially extracted, not yet fully transcribed into this note.
