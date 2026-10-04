# Jackal outdoor session 2 — 2026-10-04 — grass (slope)

Robot `cpr-j100-0751` (Jackal j100_0751). Field laptop `ali-Lenovo-V14-G3-IAP` over Ethernet. A human drove with the PS4 joystick; no autonomous motion. Planner: none (teleop).
All times are UTC on the **robot clock**, which was **3.49 s behind the laptop** and unsynchronized. The bag carries `gps_0/time_reference` for a robot↔GPS-time fit.

## Result
**Capture success, partial session.** It covers grass only: 3 complete straight passes plus 2 short ones. The session ended early because the PS4 controller battery died (0 %, confirmed in the robot journal 22:15:49). No gravel, no asphalt reference, no fast passes, no drone.

## Bag
- Path on the robot: `~/field_data/20261004T215917Z_j100_0751_s2_grass_gravel/` (2 MCAP files, 4.1 GiB). The name says "gravel", but the content is grass only.
- 21:59:18 → 22:16:59 UTC (1061 s), 610 621 messages, ≈ 0.26 GB/min. Full topic list in `bag_info.txt`.
- **Backup**: GitHub release `field-outdoor-s2-20261004`.
  - `jackal_outdoor_s2_20261004_bag.tar.part0..2`: `cat` the parts, then `tar -x` to get the bag.
  - `..._clean_v1_tables.tar`: every non-image topic as csv.gz, from `scripts/field/extract_outdoor_session.py tables`.
  - `SHA256SUMS.txt`, `bag_original_SHA256SUMS.txt`.

## Paper input/output → recorded? (supervisor list, `docs/field/PAPER_INPUTS_OUTPUTS.md`)
| Item | Recorded? | Topic / file | Problems |
|---|---|---|---|
| IN 1 UAV aerial view | **NO** | — | no drone flown this session |
| IN 2 reference trajectory v_ref | yes | `joy_teleop/cmd_vel` 17.9 Hz, `platform/cmd_vel_unstamped` | v_ref = 0.60 m/s (joystick normal-mode maximum); x_ref lane **not tape-measured**, cone spacing not logged |
| IN 3 robot (fixed) | yes | Jackal j100_0751 | geometry for tip-over (track width, wheelbase, deck height, CoM) **not measured** |
| IN 4 sensors (fixed) | yes | IMU 50 Hz, VLP-16 packets 9.9 Hz, D435 colour 30 Hz / depth 15 Hz, GNSS 3 Hz, power/BMS 1 Hz | D435 fixed **level** (cannot tilt); height/pitch not measured |
| OUT time T | yes | header stamps; `passes.csv` | — |
| OUT energy E | yes | `platform/mcu/status/power` 1 Hz, `platform/bms/state` 1 Hz, `platform/motors/feedback` 49.9 Hz | battery only 1 Hz (motor current is the 50 Hz proxy); idle baselines available (see below) |
| OUT vibration Mz / bumpiness Mω | yes | `sensors/imu_0/data_raw` 50 Hz | 50 Hz IMU, so band 1–20 Hz (paper 1–30 Hz) |
| OUT speed loss dV | partial | cmd_vel, `platform/odom`, `odom/filtered`, `gps_0/fix` | **no drone** cone track; GNSS standalone (rate dropped to ≈0.2 Hz at times); wheel odometry cannot see slip (it showed ≈24 m apparent drift after P2) |
| OUT discovered area A | yes | `sensors/lidar3d_0/velodyne_packets` | convert packets → points offline (needs velodyne_pointcloud + VLP16 calibration) |
| OUT risk d_min | data yes, scenario no | velodyne_packets | no obstacle placed beside the strip |
| OUT risk tip-over | yes | `sensors/imu_0/data` (orientation), data_raw (gyro) | static tip angle unknown (geometry not measured). Max pitch 11.9°, roll 7.6° |
| Front view (Fortin) | yes | `camera_0/color/image_raw/compressed`, `depth/image_rect_raw/compressedDepth`, camera_info | camera level → much sky; **`/j100_0751/tf` recorded 0 messages** (recorder QoS mismatch). `tf_static` is present, and odometry is in `platform/odom` |

## Passes (grass, one strip, sloped)
`passes_log.csv` holds the operator log (go/stop on the robot clock). `passes.csv` holds the trimmed straight part: the longest run within ±15° of the median heading at > 0.2 m/s, minus the first and last 1 m. Per-pass numbers are in `pass_summary.json`; the extractor's automatic segmentation is in the release tables (`passes.csv`).

| Pass | Dir | UTC start (trimmed) | Duration | Odom length | Speed (CV) | Battery P | Max pitch |
|---|---|---|---|---|---|---|---|
| P1 | out | 22:04:24.7 | 66.6 s | 35.7 m | 0.537 (0.02) | 105.7 W | 9.8° |
| P2 | back | 22:06:56.1 | 105.6 s | 56.8 m | 0.538 (0.02) | 127.9 W | 11.9° |
| P3 | out | 22:10:05.0 | 105.2 s | 55.0 m | 0.523 (0.16) | 109.4 W | 9.7° |
| P4 | back | 22:12:40.9 | 24.2 s | 13.0 m | 0.536 (0.04) | 123.9 W | 9.3° |
| P5 | back | 22:14:57.3 | 21.4 s | 11.4 m | 0.535 (0.07) | 126.8 W | 11.5° |

- The whole outbound P1 (auto-segmentation) is 58.6 m with a −28.6° heading change, so the robot curved; only 35.7 m is straight within ±15°.
- **Passes per surface: grass 5** (3 complete ≈ 55–59 m, 2 short). Gravel 0, asphalt 0.
- Speed: one speed only, ≈ 0.54 m/s (session 1: 0.54 m/s on asphalt, so directly comparable). The 0.9 / 1.3 m/s passes are missing.
- "back" draws ≈ 20 W more than "out" (124–128 W vs 106–109 W) with larger pitch, so the back direction is likely uphill. To be confirmed from IMU pitch sign and GNSS altitude.

## Idle baselines (motors on, parked)
| Window | UTC | Duration | Battery P |
|---|---|---|---|
| Start (before P1) | 22:00:22 → 22:03:33 | 190 s | 60.3 W |
| Parked after P4 (controller dead) | 22:13:07 → 22:14:48 | 101 s | 62.5 W |
| Parked at end | 22:15:27 → 22:16:52 | 85 s | 58.6 W |

Battery: 26.39 V → 26.10 V (BMS ≈ 66 % → ≈ 64 %).

## Events (`events_log.csv`)
- 21:55:07 camera launched (realsense2_camera, by the agent on the user's instruction)
- 21:59:17 recording start
- 22:00:22 idle start
- 22:03:33 P1 go
- 22:14:46 controller dead
- 22:15:17 controller back briefly
- 22:16:59 recording stop

**No UTC sync event** was performed. There was no drone, so it is not needed for this session.

## Not done / not measured
- Strip tape length and cone positions.
- Robot geometry and camera height/pitch.
- **E-stop test**: not confirmed by the operator.
- Phone photos of the strip: none logged.
- Drone footage.

## Problems
1. `/j100_0751/tf` was not recorded (QoS incompatible). For future sessions, record `/j100_0751/tf` with `--qos-profile-overrides-path` (reliability best_effort) or check `ros2 bag info` after 30 s.
2. The PS4 controller battery ended the session. Charge it fully and bring a USB cable.
3. Robot clock unsynchronized (−3.49 s).
4. GNSS rate dropped to ≈ 0.2 Hz at times (standalone NMEA).
5. Camera cannot tilt (level).

## Files
- In this folder: `passes_log.csv`, `passes.csv`, `pass_summary.json`, `events_log.csv`, `bag_info.txt`, `preflight/`, `outdoor_check/`, `trim_passes.py`.
- `light/` (10 Hz odom, cmd_vel, power, BMS, IMU tilt, GPS) is produced by `scripts/field/extract_session_light.py <bag> <out>` and shipped in the release (`..._light_csv.tar`), not in git.
