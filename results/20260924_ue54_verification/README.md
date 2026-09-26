# 20260924_ue54_verification — UE 5.4 simulator port verification

**Date:** 2026-09-24 · **Status: simulator verification, passed on every check run.** Not a terrain-awareness
result. Full write-up: [RESULTS.md](RESULTS.md).

## What was run

The HERCULES simulator was ported from UE 5.2.1 to UE 5.4.4 (HERCULES fork branch `ue54` @ `61a7a481`,
Cosys-AirSim 5.4-v3.2, Cesium for Unreal 2.21.1; Phase 3 of `docs/plans/UE54_UPGRADE_PLAN.md`). The same
12 m straight drive as a UE 5.2 reference capture (`experiments/20260924_001735_imu_rate_probe_capture`) was
repeated on `/Game/CityMapCalibrated` (Cesium only), and the homography registration check was rerun.

## Headline numbers (copied from RESULTS.md)

| Check | UE 5.2 | UE 5.4 |
|---|---|---|
| Husky resting height at spawn (NED z) | 4.813 m | 4.814 m |
| Simulator clock / wall clock | 0.999–1.000 | 1.000 |
| Pose vs kinematics (236 samples) | — | median 0.000 m, max 0.022 m |
| Genuine IMU updates | 42.1 /s | 73.6 /s and 75.5 /s (not a like-for-like comparison: image rate differed) |
| Drone tilt p95 | 3.76° | 6.68° / 6.31° (inside the 10° gate) |
| Homography error, nadir, 10 m AGL | 0.420 m | 0.405 m |
| All production gates (run 2) | — | none failed |

The 0.42 m homography residual is a property of the Husky used as fiducial, not a projection error (write-up,
note 3). Whether ≥ 60 IMU updates/s would allow the paper's 1–30 Hz label band is **not established**.

## Runs used (from RESULTS.md)

- `experiments/20260924_154018_ue54_parity_INVALID_logger_abort_capture/` — **invalid**: the IMU logger refused
  to start (pose check 2e-6 m > 1e-6 m tolerance); no IMU file. Kept, renamed.
- `experiments/20260924_154449_ue54_parity_capture/` — same segment as the 5.2 reference; speed gate not
  scorable (driver output lost when the probe crashed).
- `experiments/20260924_154617_ue54_parity2_capture/` — the next 12 m; all gates pass; `parity.json` holds the
  comparison. Its vibration statistics describe different ground and are not a parity measure.
- `experiments/20260924_ue54_first_launch/` — first 5.4 launch log.

Three tool problems were found and fixed (logger pose-check tolerance, sub-mm jitter counted as motion,
parity-probe path/overwrite bugs); see the write-up.

## Contents

| Item | What it is |
|---|---|
| `RESULTS.md` | write-up with checks, runs, fixes and reproduce commands |
| `homography/` | `frame_ue54.png`, `annotated_ue54.png`, `measurement_ue54.json` from `scripts/check_homography_alignment.py --tag ue54` |

All files tracked in git.
