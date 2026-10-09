# Plan — session 3 drone video → matched patches and readings → training-ready dataset (2026-10-08)

Goal: for every 1.5 m patch the real Jackal drove under the drone, pair (a) a top-down drone image patch cut from
a frame where the robot is not in the patch with (b) the robot's readings over that patch (Mz, Mω, energy, pitch,
speed), then freeze a dataset that ResNet18 / DINOv2 / DINOv3 can be trained on. **REAL data, domain "real";
nothing synthetic.** Same label definitions as sessions 1–2 (`scripts/field/build_trajectory_labels.py`) and the
simulation (patch 1.5 m, clearance = patch/2 + 2.5 m, knowledge base `data_pipeline.md`).

## 0. Inputs (verified 2026-10-08)
| Item | Fact | Evidence |
|---|---|---|
| Drone video | `experiments/20261007_jackal_outdoor_s3/drone/DJI_20261007172955_0016_D.MP4` (hard link to `~/Downloads`, 10.7 GB, no extra disk) | `ls -li`, same inode |
| Video | DJI Mini 5 Pro, 3840×2160 HEVC, 47.95 fps, 49 246 frames, 1027 s | OpenCV; MP4 `mvhd` |
| Per-frame telemetry | MP4 track 2 (`djmd`, `dvtm_Mini5Pro.proto`): one record per frame — drone clock µs, GPS lat/lon, altitude (mm, baro/absolute), aircraft attitude (0.1°), gimbal quaternion | protobuf decode, §2 |
| Gimbal | −70° (oblique) for most of the flight; −90° (nadir) for frames ≈ 36 000–43 200; level at take-off/landing | quaternion → Euler; frames 20 000 (oblique, sign pole leans) and 39 000 (nadir) |
| Robot in view | Jackal visible near frame centre in every downward frame (yellow bumpers) | sample frames t = 60, 300, 600, 900 s |
| Surfaces seen | asphalt, concrete sidewalk, grass, fine and coarse gravel, road paint, manholes | sample frames |
| Clock | MP4 creation 21:29:55 UTC (file name 17:29:55 EDT) **does not match**: drone-vs-robot GPS tracks fit best at lag ≈ −400 s (median 11 m). Not yet precise | GPS lag scan; velocity correlation inconclusive (robot speed ≈ constant) |
| Overlap (if lag −400 s) | robot time ≈ 21:23:15–21:40:22 → R1 M1 (whole) + most of M2: ≈ 900 s, ≈ 470 m. M3–M6 and R2 have **no drone video** in this file | `stretch_summary.txt` |
| Robot tables | R1/R2 `clean_v1_tables.tar`, SHA-256 OK against release `SHA256SUMS.txt` | `sha256sum -c` |

## 1. Data placement (disk 100 % full, 16 GB free)
- Keep the video as the hard link; never dump full 4K frames. Store only telemetry CSV, detections, and cut patches.
- Download the two `clean_v1_tables.tar` into `experiments/20261007_jackal_outdoor_s3/` (74 MB). Full bags (LiDAR for
  area / d_min) are NOT needed for the drone-patch model; defer until ≥ 20 GB is freed.
- Merge `field/outdoor-s3-20261007` (session notes, scripts) and `field/jackal-s1-s2-labels-20261004`
  (`build_trajectory_labels.py`) into `main` first — the label code lives only on those branches.

## 2. Drone telemetry extractor — `scripts/field/extract_dji_telemetry.py`
Output `…/drone/drone_telemetry.csv`: frame, t_drone_s, lat, lon, alt_m, aircraft roll/pitch/yaw, gimbal
roll/pitch/yaw (+ raw quaternion). Field meanings to confirm, each with a test written in the WORKLOG:
- gimbal pitch: −90 where the image is visibly nadir, 0 on the ground at take-off (already consistent);
- aircraft yaw vs image rotation (road direction between frames);
- altitude: take-off ≈ 280.06 → flight ≈ 290–295 → height ≈ 10–15 m. A first estimate from the robot's size
  (≈ 165 px for 0.43 m at nadir) gives ≈ 7 m with a 74° HFOV; the factor of two is **unresolved** — scale will be
  calibrated from the robot (step 3), not taken from altitude.

## 3. Robot detector in the video — `scripts/field/detect_robot_in_drone_video.py`
Yellow-bumper + black-deck colour detector at 6 Hz (every 8th frame) → pixel centre, heading in the image, size in
px. Accept: ≥ 95 % recall on 100 hand-checked frames (contact sheet), centre error ≤ 10 px. Gives the per-frame
ground scale (m/px) from the Jackal's known 0.508 × 0.430 m footprint.

## 4. Clock alignment drone ↔ robot (the critical gate)
Robot world heading from video = image heading + gimbal/aircraft yaw; compare with odometry/IMU yaw over the 15 min,
plus stop/start events (robot static in image vs odom v = 0). Search ±30 s around −400 s at 0.02 s steps.
**Accept:** single offset, residual ≤ 0.2 s, the same within 0.2 s on the first, middle and last thirds (no drift).
If it fails: stop and report — no patches are cut with an unverified clock.

## 5. Frame → ground registration
Per frame, a ground-plane homography from: intrinsics (Mini 5 Pro spec, then refined), gimbal attitude, height
(scale from step 3), and the robot as anchor (robot pixel ↔ robot pose at the aligned time; pose = odometry
locally, corrected to GPS). Oblique (−70°) frames are rectified like the simulator's tilt projection
(`test_tilt_projection.py`). **Validation (independent):** project the robot's pose at t+1…3 s into frame t's
homography and compare with the detection in frame t+1…3 s after drone motion → p95 ≤ 0.4 m (≈ ¼ patch);
frames failing are dropped and counted.

## 6. Labels per 1.5 m patch (reuse, no new definitions)
`build_trajectory_labels.py` on R1, restricted to the video window: every 0.3 m along the path — Mz (1–20 Hz,
`data_raw` 50 Hz), Mω, battery energy ∫V·I, motor energy, max |roll|/|pitch|, mean pitch, v_ref vs v_wheel, T.
Turns/loops are flagged by heading change, not dropped. dV (true slip) only if the drone track is precise enough.

## 7. Patch cutting and matching
For each label patch centre: candidate frames where the whole patch is in view, the robot is ≥ 3.25 m from the
centre, gimbal pitch is known, prefer frames *before* the robot arrives (undisturbed ground). Cut a rectified
top-down 1.5 m patch at fixed GSD (224 px). Keep all valid views (`physical_patch_id`), mark the best.
Then: dark/yellow robot-blob scan + contact sheet (knowledge base) → 0 robot-in-patch.

## 8. Surface annotation (needs the user)
Pre-proposed surface per segment from the drone frames (asphalt / concrete / grass / fine gravel / coarse gravel);
**the user confirms** them. Used only for the surface-oracle baseline and grouped reporting, never as model input.

## 9. Freeze the dataset — `datasets/20261008_jackal_s3_drone/`
Manifest (domain "real", git commit, video SHA-256, clock offset + residual, registration error, settings) and
`acceptance.json`: n patches per surface; label variance > 0; Mz not speed-driven (Spearman |ρ| < 0.30 — one speed
only, so expect this to be untestable and say so); robot-in-patch = 0; clock and registration gates passed.
Splits: leave-one-stretch-out and 10 m spatial blocks with a 3 m buffer (no same-run neighbour leak — Protocol-P
lesson, `results/20261003_blur_investigation/`).

## 10. Training (after acceptance, `results/`)
Constant and surface-oracle baselines, ResNet18 (paper), frozen DINOv2 and DINOv3 + identical heads, same splits,
bootstrap CIs by block. Report against the oracle: if the oracle matches the models, the models learn surface type
only. Expected size ≈ 470 m → ≈ 1 500 overlapping patches, ≈ 300 independent: an exploratory real-data result, one
speed (0.53 m/s), one day, one site.

## Open questions for the user
1. Are there other DJI files (…_0015, …_0017) covering R1 M3–M6 and R2 (after ≈ 21:40)?
2. Was the phone/drone clock set automatically? (explains the −400 s)
3. Surfaces per stretch (step 8).
