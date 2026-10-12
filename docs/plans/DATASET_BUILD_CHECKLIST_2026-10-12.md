# Dataset build + ResNet18 drone/front retraining — checklist (2026-10-12)

User request (2026-10-12): one dataset folder (drone, front, robot readings), ResNet18 like the paper on drone and front
patches with annotated pictures to check, DINOv2/v3 frames with features, a sheet of Mz / Mω / Mp, graphs per surface,
and the professor's input/output list explained layer by layer. Rules: no invented facts, plain progress, tick the list.
Disk: 28 GB free (99 % full) → files are HARD-LINKED (no copy, no extra space), nothing moved or deleted.

Root: `datasets/20261012_SAFIR_dataset/` (not in git: size). Results: `results/20261012_SAFIR_dataset/`.

- [x] 1. Dataset folder (7.8 GB new; front frames and tables hard-linked)
  - [x] 1a robot readings per recording (s1, s2, s3 R1, s3 R2): all extracted topic tables (hard links) + index
  - [x] 1b front camera frames (hard links to the extracted D435 JPEGs) + per-frame time/pose CSV
  - [x] 1c drone frames from both videos (1 per s, 1920 px) + per-frame time/robot-position CSV
  - [x] 1d README with the structure
- [x] 2. ResNet18 like the paper, drone and front
  - [x] 2a front patches re-cut with the depth-measured mount (0.452 m, 3.7° up; old runs used the 0.50 m estimate)
  - [x] 2b paired drone/front datasets (same patches, ≤ 5 m front views)
  - [x] 2c train ResNet18 (paper protocol, 5 spatial folds, 3 seeds, GPU) on drone and front: Mz, Mω, Mp (battery), motor energy
  - [x] 2d annotated pictures to check: front frames with the patch squares, drone frames with the patches, side-by-side patch sheets
- [x] 3. DINOv2 / DINOv3 folder: frames + features (PCA colour picture per frame + compact feature file)
- [x] 4. Sheet: Mz, Mω, Mp (+ motor energy, speed, surface, steady flag) per 1.5 m patch, all recordings
- [x] 5. Graphs: Mz, Mω, Mp per surface
- [x] 6. Professor's input/output list (`docs/field/PAPER_INPUTS_OUTPUTS.md`) mapped layer by layer to the code and data

Problems found (filled in as they appear):

1. **Old front patches used an estimated mount** (0.50 m, 3.5° up). Fixed: re-cut with the depth-measured mount
   (0.452 m, 3.7° up) → 887 paired spots (was 885). Evidence: `datasets/20261012_SAFIR_dataset/patches/`.
2. **Front patches are heavily smeared** (bird's-eye view from a 0.45 m high camera stretches a thin strip of pixels over
   1.5 m), drone patches are sharp. This is the paper's distance-blur effect, visible in `annotated/pair_sheets/`.
   Not a bug; it is the physics of a low camera.
3. **Colour differs between cameras** (front dull green-grey, drone bright): different exposure / white balance. Each model
   is trained on one camera only, so the comparison stays fair; mixing cameras in one model would need colour matching.
4. **Energy per patch follows slope as much as surface.** Packed gravel shows the lowest energy because it was driven
   mostly downhill (median pitch +1.5°; positive IMU pitch = downhill, checked against LiDAR in
   `results/20261011_slope_check/`). Grass: uphill 184 J vs downhill 123 J per 1.5 m. Surface-only energy maps are
   therefore biased by the slope of the training drives.
5. **Mp (battery, 1 Hz) per 1.5 m patch is coarse** (~3 readings per patch); per-surface medians are shown but per-patch
   values are noisy (see `results/20261012_battery_mp_training/`).
6. **No Excel library was installed**: added `openpyxl==3.1.5` to the project venv only (`ml/requirements-terrain.txt`).
7. **Disk 99 % full** (26 GB free): DINO features stored as 32 PCA components (76 % of the variance for DINOv2 drone),
   not the full 384-d tokens.
8. **Outputs not predicted yet:** speed loss (only wheel-based dV), discovered area, obstacle distance, tip-over (labels
   exist; see `docs/field/INPUTS_OUTPUTS_LAYER_BY_LAYER.md`).
9. **ResNet18 drone vs front with the measured mount: still no reliable drone advantage** at 2–5 m (vibration +4.3 %
   [−8.3, +14.3]); the camera mount was not the reason. Drone better only for Mp on grass. Evidence:
   `results/20261012_SAFIR_dataset/resnet18_drone_front/RESULTS.md`.
10. **The paper's flat chessboard cannot be used on the Jackal** (camera 0.45 m high, tilted up): use an upright board
    (`docs/field/CHESSBOARD_CAMERA_MOUNT_PROTOCOL.md`).
