# Work log — Step 2 of the trajectory-outcome plan: brake, control log, LiDAR logging (2026-10-01)

Plan: `docs/plans/TRAJECTORY_OUTCOME_PLAN_2026-10-01.md` (Step 2), decision D-016. Approved by the user ("ok", after
the Step 1 report). Simulation only.

## Step 1 — Code (no simulator)
- `scripts/drive_control.py` (new): `speed_command` (the drive's PI + feed-forward throttle, plus an optional brake when
  over speed by more than a deadband; integral frozen while braking) and `lane_reference` (reference point and signed
  cross-track error of a heading-hold drive). Tests `scripts/tests/test_drive_control.py` (3 pass): with the brake off
  the function equals the old inline controller exactly on 5000 random inputs; brake only above the deadband, capped,
  integral frozen; lane projection and sign.
- `scripts/drive_straight_capture.py`: uses `speed_command`; new `--brake-kp` (default 0 = never brake, the controller
  of every earlier capture), `--brake-deadband` (0.05 m/s), `--max-brake` (1.0), `--stuck-s` (default 3 s, as before),
  `--lidar-hz` (default 0 = off). Always writes `Husky1/control.txt` (per control tick, CarState clock: position, yaw,
  reference point and heading, reference speed, reported speed, throttle, brake, steering, rpm, cross-track, new
  collision). Metadata gains brake settings, stuck window, control-log path, collision counts by object, LiDAR rate and
  scan count. Parsed outputs unchanged (`spd=` progress lines, `stuck`, `drive_mode`).
- `scripts/lidar_logger.py` (new): own process like `front_camera_logger.py`; per new scan `Husky1/lidar/<t>.npy`
  (float32 N × 3 as returned) + `lidar_pose.txt` (sensor pose from the same response) + `lidar_info.json`.
- `scripts/tt_capture_run.py`: passes `--brake-kp`, `--stuck-s`, `--lidar-hz` through.
- `scripts/trajectory_outcomes.py`: reads `control.txt` when present (window mean throttle and brake, collisions);
  regression on an old capture: identical windows and values, new fields empty.
- Why the LiDAR crash risk is lower than the plan assumed: the Husky LiDAR was `Enabled: true` in the settings of
  every 2026-09-30/10-01 capture (`airsim_settings.json` copies), and Unreal runs an enabled sensor every tick whether
  or not it is read, so it already ran through 29 drives on this map without a crash. What is new is reading it.

## Step 2 — Simulator up, track rebuilt
- `rae sim start --ue 54 --map /Game/RuralAustralia/Maps/RuralAustralia_Example_01` → `experiments/20261001_131616_sim_start/`.
  Exit 3 "HUSKY NOT RESTING (z 1.16, speed 0.83)": the Husky rolled ≈ 2.6 m after landing and rested at N 1.97, E −1.63
  10 s later (checked); `slomo 1` is restored before that check (`start_cesium_sim.py` line 120 before 128). First time
  seen in any sim-start log; harmless here because every drive places the Husky. Knowledge base: `simulator.md`.
- `rae drone up --agl 20`: READY, 20.2 m above the Husky, tilt 5.6°.
- `build_test_track.py --seed 0 --out results/20261001_step2_brake_logging/track_seed0 --ground-cache
  results/20260926_test_track/ground_grid_collision.npz`: 2112 objects, layout identical to the 2026-09-26 record.

## Step 3 — Test drives (design fixed before driving)
- T1 `s2_nobrake`: lane E 8 north on seed 0 (gravel → smooth on the downhill → rock), brake off, LiDAR 10 Hz.
  Expect (Step 1 diagnosis): smooth windows overspeed (ratio > 1.1) with throttle ≈ 0 in `control.txt` → the inferred
  cause becomes measured. If throttle is NOT ≈ 0 there, the diagnosis is wrong and must be revisited.
- T2 `s2_brake`: same lane, `--brake-kp 2.0` (deadband 0.05 m/s). Pass: smooth-window mean speed ratio within
  0.92–1.08 and no braking-induced dip below 0.75 m/s on smooth; gravel and rock speeds as before (within ±0.05).
- T3 `s2_brake_south`: lane E 7 south, `--brake-kp 2.0`: the brake should rarely act (uphill); speeds as before.
- LiDAR (all three): scans written at ≈ 10 Hz, no simulator crash, point frame determined from the data.

### T1 — `experiments/20261001_131838_s2_nobrake01_capture` (brake off, LiDAR 10 Hz): gates PASS
- Control log 542 rows over 33.8 s (**16 Hz**: the loop's real rate with all its RPC calls, not the nominal 20 Hz).
- Per strip (N ±1 m inside): gravel speed 0.877, throttle 0.423; **smooth 1.079 m/s (max 1.304) at throttle 0.053**;
  rock 0.848, throttle 0.170. The Step 1 diagnosis is now measured: on the smooth downhill the controller has nearly
  cut the throttle and the robot still overspeeds. No collisions reported. LiDAR: 229 scans from 368 polls, no crash.

### T2 — `experiments/20261001_132013_s2_brake02_capture` (`--brake-kp 2.0`): gates PASS, but the brake did not work as designed
- Smooth mean 0.868 m/s (max 0.953), **but the robot stopped dead once on smooth (0.952 → 0.000 m/s within 0.29 s)**
  after a brake command of only 0.005, then re-accelerated at full throttle.
- **Cause, from the HERCULES source** (`HERCULES54/Unreal/Plugins/AirSim/Source/Vehicles/SkidSteer/SkidVehiclePawnApi.cpp`,
  `updateMovement`): the API `brake` field is overwritten with 0 (line 36); braking comes only from **negative
  throttle** (`brake = -throttle`, lines 54–59). A throttle change non-zero → 0 sets `move_completed_`, and 0 → non-zero
  sets `move_started_`, which forces **throttle 0 and steering 0** for that tick (lines 61–66).
- **Measured in both drives:** every tick with throttle exactly 0 is followed by a speed drop of 0.08–0.22 m/s within
  ≈ 0.1 s (≈ 2–4 m/s²); with a 0.29 s loop stall it became a full stop. T1 had 5 such ticks (its dips on smooth and
  rock), T2 20 (my brake mode sent throttle 0 whenever it "braked").
- **Refined overspeed cause:** downhill the PI throttle is small but positive, so the drive stays engaged and nothing
  slows the robot; the occasional exact-zero tick produces a hard dip. Hence the sawtooth in Step 1's speed plot.
- **Change:** brake mode now sends **negative throttle** (= proportional brake in HERCULES) and, when not braking, never
  less than a small positive throttle (0.02), so exact zero (hard stop) never occurs. Brake off stays identical to the
  old controller.

### T3 — `experiments/20261001_132440_s2_brake03_capture` (brake mode v2: negative throttle, `--brake-kp 4.0`): gates PASS
- Per strip (N ±1 m inside): gravel 0.867, **smooth 0.936 (max 1.000, min 0.800)**, rock 0.895 (T1: 0.877 / 1.079 /
  0.848). No exact-zero throttle ticks; 71 braking ticks. Meets the T2 pass rule inside the strips.
- **But the dip rule fails at the strip entry:** 0.473 m/s at N 25.66 (smooth starts at N 25). Tick by tick: during
  negative throttle the speed **rises** (0.955 → 0.999 in 0.4 s, 0.954 → 0.991), i.e. negative throttle coasts, it
  does not brake; the drop comes when the throttle flips back to positive (0.999 → 0.832 in one tick; 0.991 → 0.473
  across a 0.28 s loop stall). So on this vehicle **no input gives a gradual brake**: the API brake is ignored, negative
  throttle coasts, and both exact-zero throttle and the switch from negative back to positive act as hard stops.
- Outcome windows (`outcomes/`, `trajectory_outcomes.py` on T1–T4, 2 cruise windows per surface and drive): smooth
  Mz 0.003 (T3) vs 0.035 (T1) — the jolts do not raise vibration in these windows; smooth speed ratio 1.035 vs 1.224.

### T4 — lane E 7 south (uphill), `--brake-kp 4.0`
- Attempt 1 (`experiments/20261001_132616_s2_brake04_capture`, empty folder kept): "IMU logger did not start" — the
  known self-check failure on a Husky still settling after placement (`docs/knowledge_base/capture.md`, "IMU logger exits
  before the run"); not related to the new code (it fails before the LiDAR logger starts). Retried.
- Attempt 2 `experiments/20261001_132724_s2_brake04_capture`: gates PASS; the brake never engaged (0 % of ticks);
  gravel 0.871, smooth 0.860, rock 0.864 m/s vs the Step 1 uphill means 0.866 / 0.871 / 0.852: brake mode is neutral
  uphill.

## Step 4 — LiDAR (all four drives)
- 229 / 247 / 236 / 242 scans, no simulator crash (the sensor had also run enabled all session). ≈ 6.2 scans/s written
  from 10 Hz polling (median 0.19 s between scan time stamps); ≈ 23 MB per 31 m drive before the zero-row fix.
- **Every response has 8192 slots: ≈ 4400 real points, the rest exactly (0, 0, 0)** (padding; they would read as an
  obstacle at 0 m). Consecutive scans share 12 points: genuinely new scans. Beam elevations −10° … +10°.
- **`LidarData.pose` is all zeros**; the points are in the sensor's local frame. Rotation test: southbound tall-object
  cells (> 1 m above ground) overlap the northbound map 47 % when rotated by the vehicle yaw vs 26 % without → the frame
  **turns with the vehicle**. `lidar_logger.py` now drops the zero rows and documents both facts in `lidar_info.json`.
- `lidar_check.py` (prototype labels): closest obstacle (> 0.5 m above a per-scan ground plane, 0.8–20 m) 2.96–3.50 m
  per drive; discovered area (0.5 m cells with a return within 15 m) 1255–1267 m² per 31 m drive, growing along the drive.
  The obstacle definition (thresholds, ground model on strips and slopes) still needs care before Step 4 uses it.
- Simulator stopped (`rae sim stop`), nothing running.

## Step 5 — Outcome of Step 2 and the decision it needs
- Done: per-tick control log, LiDAR logging (closest-obstacle and area labels computable), stall window option,
  `trajectory_outcomes.py` reads throttle/brake/collisions. Brake off is unchanged (5000-input equality test).
- **Not achieved: smooth speed holding downhill.** Brake mode holds the mean speed (smooth 1.035× vs 1.224×) only
  through abrupt drops, because the HERCULES Husky has no gradual brake. Options for the user: (a) use brake mode and
  flag downhill windows; (b) outcome drives uphill/flat only on this track; (c) patch `SkidVehiclePawnApi.cpp` to pass
  the API brake to Chaos and rebuild the plugin, then repeat the UE 5.4 verification (kinematics guard etc.).
