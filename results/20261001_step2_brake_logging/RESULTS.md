# Step 2 of the trajectory-outcome plan: control log, LiDAR logging, braking (simulation, 2026-10-01)

**Goal (plan Step 2):** log what the simulator was missing for outcome labels, namely the reference, the commands and
collisions at every control tick and the LiDAR, and stop the robot overspeeding downhill (Step 1's artifact).
Every step is in `WORKLOG.md`.

**Answer:**
- **Logging works.** Every capture now writes `Husky1/control.txt` at the loop's real rate (≈ 16 Hz): reference point
  and heading, reference speed, reported speed, throttle, effective brake, steering, rpm, cross-track error, new
  collisions. `--lidar-hz 10` logs about 6 LiDAR scans/s in its own process, with no simulator crash in 4 drives.
- **The risk and area labels can be computed from the LiDAR:** closest obstacle 3.0–3.5 m and discovered area
  1255–1267 m² per 31 m drive (prototype definitions, `lidar_check.py`).
- **The Step 1 diagnosis is now measured:** without a brake, the throttle on the smooth downhill is 0.05 on average
  and the robot still runs at 1.08 m/s (peak 1.30).
- **Gradual braking is not possible on this simulated vehicle.** The HERCULES skid-steer ignores the API brake.
  Negative throttle only coasts. Exact-zero throttle, and the switch from negative back to positive, both stop the
  robot hard (2–4 m/s²). Brake mode therefore holds the *mean* speed (smooth ground 1.035× the reference instead of
  1.224×) through jolts, one of which dropped the speed to 0.47 m/s. It is neutral uphill. **Choosing how Step 3 deals
  with downhill driving is a decision for the user** (below).

![step 2](step2_summary.png)

## What was built
| File | Change |
|---|---|
| `scripts/drive_control.py` (new) | `speed_command` (the drive's PI controller, unchanged with the brake off; brake mode sends negative throttle above a deadband and never exactly 0 below it) and `lane_reference` |
| `scripts/tests/test_drive_control.py` (new, 4 pass) | brake off equals the old inline controller on 5000 random inputs; brake mode; no exact zero; lane projection |
| `scripts/drive_straight_capture.py` | uses `speed_command`; `--brake-kp`, `--brake-deadband`, `--max-brake`, `--stuck-s`, `--lidar-hz`; writes `control.txt`; metadata: brake settings and mode, stuck window, collisions by object, LiDAR rate and scans. Defaults reproduce earlier captures |
| `scripts/lidar_logger.py` (new) | LiDAR in its own process: `lidar/<t>.npy` without the zero padding, `lidar_pose.txt`, `lidar_info.json` |
| `scripts/tt_capture_run.py` | passes `--brake-kp`, `--stuck-s`, `--lidar-hz` through |
| `scripts/trajectory_outcomes.py` | per-window throttle, brake and collisions from `control.txt` (empty for older captures; regression identical) |

## Test drives (seed-0 track rebuilt identical to the 2026-09-26 record; lane E 8 north crosses gravel → smooth on the ≈ 1.5° downhill → rock)
| Drive | Setting | Smooth: mean speed (min–max) | Throttle on smooth | Note |
|---|---|---|---|---|
| T1 `s2_nobrake01` | brake off | **1.079** (0.893–1.304) | 0.053 | the overspeed; 5 exact-zero ticks, each a hard dip |
| T2 `s2_brake02` | brake v1 (throttle 0 + API brake) | 0.868 (**−0.025**–0.953) | 0.483 | API brake ignored; throttle 0 stopped the robot dead |
| T3 `s2_brake03` | brake v2 (negative throttle, kp 4) | 0.936 (0.800–1.000) | 0.255 | mean held; **0.473 m/s jolt at the strip entry** |
| T4 `s2_brake04` | brake v2, lane E 7 **south** (uphill) | 0.860 (0.841–0.883) | 0.552 | brake never engaged; speeds = Step 1 uphill means ±0.012 |

(Strip statistics over N ±1 m inside each strip, from `control.txt`; windows in `outcomes/`.) All four drives passed
the capture gates. One T4 attempt failed before driving with the known IMU-logger self-check on a settling Husky
(retried; empty folder kept).

## Why the simulated Husky cannot brake gradually (evidence)
- Source: `HERCULES54/Unreal/Plugins/AirSim/Source/Vehicles/SkidSteer/SkidVehiclePawnApi.cpp`, `updateMovement`:
  the API brake is overwritten with 0 (line 36); brake input comes only from negative throttle (lines 54–59); a throttle
  change to or from exactly 0 sets `move_completed_` / `move_started_`, and the latter forces throttle 0 and steering 0
  for that tick (lines 61–66).
- Measured: every exact-zero tick is followed by a 0.08–0.22 m/s drop within ≈ 0.1 s (T1, T2); during negative
  throttle the speed rises as when coasting (T3: +0.044 m/s in 0.4 s); the flip back to positive drops it (T3).

## LiDAR facts (this build)
8192 slots per response, ≈ 4400 real points and the rest exactly (0, 0, 0); `LidarData.pose` all zeros; points in the
sensor frame, which turns with the vehicle (rotation test: 47 % vs 26 % map overlap). The logger now drops the zero rows;
the vehicle pose places each scan in the world.

## Decision needed before Step 3
1. **Brake mode as is:** mean speed held downhill, but jolts; flag downhill windows and treat speed dips there with care.
2. **Uphill and flat drives only** on this track: clean speed control, but no downhill outcomes.
3. **Patch the plugin** to pass the API brake to Chaos (one line in `SkidVehiclePawnApi.cpp`) and rebuild, then repeat
   the UE 5.4 verification (kinematics guard, clock, IMU rate). Most realistic (the Jackal's motor controllers brake),
   but it touches the simulator build.

## Consequence for Step 1
Step 1's speed-dip result (rock dips lower than smooth on uphill drives) may partly include controller hard stops: an
exact-zero throttle tick happens whenever the PI output drops to 0, for example after a bounce on rock. Uphill this is
less likely (the throttle stays high) but not excluded, because old captures have no control log. Noted in
`results/20261001_outcome_labels_existing/RESULTS.md`.

## Limits
Simulation only; 4 test drives on one lane pair; LiDAR obstacle and area definitions are prototypes; the effort proxy
(throttle × rpm) is not usable: the reported rpm is capped at 500 (median 499 while moving) and does not follow the
throttle (correlation −0.26 to +0.14 across T1–T4).

## Files
`WORKLOG.md` · `RESULTS.md` · `track_seed0/` (layout record) · `outcomes/` (`trajectory_outcomes.py` on T1–T4) ·
`lidar_check.py` → `lidar_check.json`, `step2_summary.png`. Captures: `experiments/20261001_1318*_s2_nobrake01_capture`,
`…_132013_s2_brake02_…`, `…_132440_s2_brake03_…`, `…_132724_s2_brake04_…` (+ the empty failed attempt `…_132616_…`).
