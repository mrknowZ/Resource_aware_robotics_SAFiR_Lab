# Results — Jackal outdoor session 1 (2026-09-26, asphalt road)

Experiment record: [`experiments/20260926_jackal_outdoor_s1/`](../../experiments/20260926_jackal_outdoor_s1/README.md).
Produced by `scripts/field/extract_outdoor_session.py` + `scripts/field/analyze_outdoor_session.py`
on the robot, 2026-09-28. Real Jackal data; one surface; human teleoperation.

## Findings

| # | Finding | Evidence |
|---|---|---|
| F1 | All core streams recorded cleanly: IMU raw/filtered, odometry, motor feedback at 49.98–50.02 Hz; no non-increasing header stamps; max IMU gap 0.08 s | `qa_report.json` |
| F2 | Three straight constant-speed lane passes: P1 out 50.55 m / 94.4 s, P2 out 58.01 m / 107.9 s, P3 return 49.96 m / 92.6 s; speed 0.536–0.540 m/s (SD ≤ 0.016) | `lane_passes.csv`, fig 1 |
| F3 | **Vibration signal is strong**: median vertical-accel band power (1–20 Hz, 2 s windows) 0.294–0.304 (m/s²)² moving vs 0.000408 stationary ≈ **719–746×** (plan criterion C2 met on this surface) | `vibration_summary.csv`, fig 3 |
| F4 | **Repeatable on the same surface**: the three passes' median 95 % bootstrap CIs overlap (P1 0.272–0.337, P2 0.254–0.313, P3 0.273–0.327); outbound and return agree (C4 direction check met). C3 (surface separation) **not testable**: one surface | fig 3 |
| F5 | Spectra of all three passes coincide, with peaks near 7–8 Hz and 15.5 Hz; the 15.5 Hz peak appears in every pass at the same speed, so it may be platform-driven (drivetrain/tyre) rather than terrain — **not verified**; test with a second speed/surface | fig 4 |
| F6 | Built-in GNSS works outdoors: 7 035 reassembled GGA fixes, all checksum-valid, quality 1 (standalone), median HDOP 0.94, 10 satellites. Tracks wander several metres around the straight odometry lines → **GNSS alone cannot register aerial patches**; use cones/markers visible from the UAV + odometry | fig 2, `gnss_local_enu.csv` |
| F7 | Lane length disagreement: GNSS start→end cone 47.2 m vs straight odometry passes 50–62 m. Needs a tape measurement | `experiments/…/lane_markers.json` |
| F8 | TF conflict `imu_0_link` (parents `odom` and `chassis_link`) confirmed in the recorded data | `qa_report.json` |
| F9 | Battery 28.77 V → 28.48 V over 46 min (no energy claim; BMS current sign unverified) | `summary.json` |

Label band: the IMU is 50 Hz (Nyquist 25 Hz), so the paper's 1–30 Hz band is **not reproducible**; 1–20 Hz is the declared adaptation.

## Inputs and outputs (for the paper)

| Stage | Input | Output | Status |
|---|---|---|---|
| 1 Ground capture | Jackal IMU 50 Hz, wheel/EKF odometry 50 Hz, D435 RGB-D 30 Hz, VLP-16 10 Hz, GNSS ~1 Hz, BMS, TF, joystick | 137 GB MCAP (robot); clean tables + H.264 video + pass-window depth/LiDAR (release) | Done (1 surface) |
| 2 Aerial capture | UAV nadir video over the lane with visible cones | Raw MP4 + sync events | **Not done this session** |
| 3 Registration | Cone pixels ↔ cone positions; video↔robot clock fit | Image→ground homography, robot trace in image | Needs stage 2 |
| 4 Self-supervised label | IMU windows along the robot trace, speed from odometry | Band power 1–20 Hz per patch (this session: per 2 s window ≈ 1.07 m at 0.54 m/s) | Method validated on asphalt (F3–F4) |
| 5 Model | Aerial patches under the trace | ResNet18 vs DINOv2 cost prediction, same held-out split | Needs ≥ 2 surfaces + aerial imagery |
| 6 Evaluation | Held-out predictions vs IMU labels | Error / rank correlation, cost map | Later |

## Files

| File | Content |
|---|---|
| `fig1_speed_timeline.png` | Speed over the session, lane passes shaded |
| `fig2_gnss_track.png` | GNSS track in metres from the start cone |
| `fig3_vibration_by_pass.png` | Per-window band power: stationary vs P1–P3 |
| `fig4_vibration_spectrum.png` | Mean PSD per group |
| `frames/P*_start.jpg`, `P*_end.jpg` | D435 frames at the start/end of each straight pass |
| `lane_passes.csv` | Trimmed straight passes (UTC, distance, speed, heading) |
| `motion_segments.csv` | All detected motion segments (untrimmed) |
| `vibration_windows.csv`, `vibration_summary.csv` | Per-window and per-group band power, bootstrap CI |
| `gnss_local_enu.csv` | Reassembled GGA with local E/N metres |
| `qa_report.json` | Per-stream counts, rates, gaps, TF parent conflicts |
| `summary.json` | Machine-readable summary |

## Getting the dataset on the workstation

Private GitHub release `field-outdoor-s1-20260926`:

```bash
git fetch origin && git switch field/outdoor-s1-20260926
mkdir -p datasets/field/20260926_jackal_outdoor_s1 && cd datasets/field/20260926_jackal_outdoor_s1
gh release download field-outdoor-s1-20260926 -R mrknowZ/Resource_aware_robotics_SAFiR_Lab
sha256sum -c SHA256SUMS.txt && for f in *.tar; do tar -xf "$f"; done
```

Contents after extraction (`clean_v1/`): `tables/*.csv.gz` (every non-image topic, UTC header time `t` and bag time `t_bag`),
`media/d435_color.mp4` (all 82 036 frames, 30 fps index) + `media/d435_color_frames.csv.gz` (frame → timestamp),
`media/depth_png16/` (1 153 uint16 mm depth images, 2 Hz inside passes ± 5 s), `media/lidar_npz/` (1 207 VLP-16 clouds, same windows),
`passes.csv`, `qa_report.json`. The raw 137 GB MCAP stays on the robot.
