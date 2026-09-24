# UE 5.4 port — simulator verification (Phase 3 of `docs/plans/UE54_UPGRADE_PLAN.md`)

**Date:** 2026-09-24 · **Engine:** UE 5.4.4 (binary, `~/hercules_ws/UE_5.4`) ·
**Simulator code:** HERCULES fork branch `ue54` @ `61a7a481` (Cosys-AirSim 5.4-v3.2 + HERCULES + our fixes) ·
**Project:** `~/hercules_ws/HERCULES54/Unreal/Environments/Blocks`, map `CityMapCalibrated` (Cesium only),
Cesium for Unreal 2.21.1 · **Launch:** standalone `-game` 960×540 via
`scripts/start_cesium_sim.py --ue … --project …` · **Robots:** CPHusky + quadrotor (simulation only).
**Reference:** the 5.2 run `experiments/20260924_001735_imu_rate_probe_capture` (same spawn, heading 0°,
12 m straight at 0.9 m/s, glide 2 s / 2 m/s, 10 m AGL, 4 m lead).

## Verdict

**The 5.4 simulator reproduces 5.2 behaviour on every check run.** No check failed on the
simulator side. Two scoring-tool problems were found and fixed along the way (below).
Not yet done: a full round-2 route repeat with label-distribution comparison, and the Fab plugin.

## Results

| Check | UE 5.2 | UE 5.4 | Pass rule | Result |
|---|---|---|---|---|
| Build | — | 0 errors, 3 deprecation warnings | compiles | ✅ |
| RPC up (first launch, incl. shader compile) | — | 352 s | ports 41451/41452 open | ✅ |
| Husky resting height at spawn (NED z) | 4.813 m | 4.814 m | same terrain/physics | ✅ |
| Simulator clock / wall clock | 0.999–1.000 | 1.000 | 1.00 ± 0.02 | ✅ |
| Kinematics guard: gyro non-zero while driving | yes | yes | not all zero | ✅ |
| Pose vs kinematics (both APIs, 236 samples while driving) | — | median 0.000 m, max 0.022 m | < 0.05 m | ✅ |
| Genuine IMU updates | 42.1 /s | 73.6 /s and 75.5 /s | ≥ 33 /s | ✅ (see note 1) |
| Ground speed from poses vs car-reported | — | 0.91 vs 0.88 m/s | ±10 % | ✅ |
| Speed start→12 m, from poses | 0.925 m/s | 0.934 / 0.936 m/s | comparable | ✅ |
| Drone tilt p95 | 3.76° | 6.68° / 6.31° | ≤ 10° | ✅ (higher; see note 2) |
| Drone at 7–13 m AGL | 100 % of frames | 100 % | ≥ 90 % | ✅ |
| Husky in image footprint | 100 % | 100 % | ≥ 90 % | ✅ |
| Homography: corrected-convention error, nadir, 10 m AGL | 0.420 m | 0.405 m | same as 5.2 (see note 3) | ✅ |
| Homography: predicted / detected Husky pixel | (640,620) / (638,666) | (640,617) / (638,662) | within a few px | ✅ |
| All production gates of `run_route_session.check_run` (run 2) | — | none failed | none | ✅ |

**Note 1 — IMU rate.** 5.4 gave ~75 genuine IMU updates/s against 42 on 5.2. The runs are not
fully comparable: the 5.2 run captured ~1.5 images/s (21 in 14.3 s) and image renders are known to
cost frame rate (`experiments/20260924_cesium10e_session/session.log`); the 5.4 runs captured 1/s
(12 in 14.2 s). If ≥ 60 updates/s holds at 2 images/s, a 1–30 Hz label band (the paper's) may become
possible — **not established; needs a dedicated test.**

**Note 2 — tilt.** Higher on 5.4 (6.3–6.7° vs 3.8°) but inside the gate. Watch it on longer routes.

**Note 3 — homography.** The ≤ 0.3 m target first written in the plan was wrong. The same test
on 5.2 (`results/20260921_homography_alignment_check/RESULTS.md`) gives 0.420–0.436 m, a constant
offset along the Husky's heading: the distance from the Husky's pose origin to the centroid of its
sharpest mesh region. It is a property of the fiducial, not a projection error. 5.4 matches it.

## Runs

| Run | What | Status |
|---|---|---|
| `experiments/20260924_154018_ue54_parity_INVALID_logger_abort_capture/` | 1st attempt | **invalid**: IMU logger refused to start (pose check 2e-6 m > 1e-6 m tolerance); no IMU file. Kept, renamed. |
| `experiments/20260924_154449_ue54_parity_capture/` | repeat of the 5.2 route (spawn → 12 m) | valid; speed gate not scorable (driver output lost when the probe crashed on a path bug) |
| `experiments/20260924_154617_ue54_parity2_capture/` | next 12 m straight ahead | valid; all gates pass; `parity.json` has the full comparison |
| `results/20260924_ue54_verification/homography/` | alignment check | `measurement_ue54.json`, `annotated_ue54.png` |
| `experiments/20260924_ue54_first_launch/` | first 5.4 launch log | |

Run 2 is on a different 12 m segment from the 5.2 reference. Its vibration statistics (accel-z std
0.098 vs 0.535) describe different ground and are **not** a parity measure. Run 1 is on the same
segment: accel-z std 0.410 vs 0.535, gyro std within ~25 %.

## Tool problems found and fixed

1. **`scripts/imu_logger.py` pose-check tolerance was 1e-6 m.** *What:* the logger aborted on 5.4.
   *Why:* its two pose calls are sequential, and a physics tick between them moved the settling
   Husky 2e-6 m. *Fix:* default 1e-3 m. Corrupted kinematics (the failure this guards against) are
   metres off, so it is still caught by a factor of more than 1000.
2. **`run_route_session.check_run` counted sub-mm jitter as motion.** *What:* ground speed read
   0.251 m/s against 0.88 reported. *Why:* on 5.4 a parked Husky still shifts ~1e-6 m per sample, so
   ~26 s of parked rows after the drive entered the average. *Fix:* only steps > 1 mm count as
   motion. Result: 0.91 m/s.
3. **`scripts/ue54_parity_probe.py` (new).** A path bug crashed run 1's scoring. Also,
   `--score-only` overwrote run 2's live pose-vs-kinematics measurement. Both are fixed. The
   measured values (median 0.0, max 0.0223, n 236) were put back from that run's console output,
   and this is marked in `parity.json`.

## Reproduce

```bash
python3 scripts/start_cesium_sim.py --ue ~/hercules_ws/UE_5.4/Engine/Binaries/Linux/UnrealEditor \
  --project ~/hercules_ws/HERCULES54/Unreal/Environments/Blocks/Blocks.uproject \
  --log <dir>/unreal.log --rpc-timeout 3300          # herculesvenv python
python3 scripts/ue54_parity_probe.py --reference experiments/20260924_001735_imu_rate_probe_capture --tag ue54_parity
python3 scripts/check_homography_alignment.py --out results/20260924_ue54_verification/homography --tag ue54 --goto-lead 0 --agl 10
```
