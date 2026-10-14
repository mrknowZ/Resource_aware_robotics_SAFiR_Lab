# Jackal j100_0751 — reference sheet (the research robot)

**Read this before any analysis that depends on the robot.** The SIMULATION robot is a Husky, with its own sheet:
`docs/reference/HUSKY_SIM_REFERENCE.md`. Never use a Jackal value for the simulated Husky, or the reverse. The research robot is the Clearpath **Jackal**
`cpr-j100-0751`, not the paper's Warthog (Fortin et al.). Every number below comes from the robot's own recorded data
or URDF, with its source; "not measured" means nobody has measured it yet. Update this file when something new is
measured. Last update: 2026-10-12.

## 1. Body (URDF published by the robot, `datasets/field/*/tables/robot_description.txt`)

| Item | Value | Source |
|---|---|---|
| Chassis box (L × W × H) | 0.42 × 0.31 × 0.184 m | URDF `chassis_link` |
| Mass | chassis 16.5 kg + 4 wheels × 0.48 kg + VLP-16 0.83 kg ≈ **19.3 kg** (without battery payload extras, laptop, cables) | URDF |
| Wheels | 4, radius **0.098 m**, width 0.04 m, skid-steer | URDF |
| Wheelbase (front–rear axle) | **0.262 m** (±0.131 m) | URDF |
| Track width (wheel centre to centre) | **0.376 m** (±0.188 m) | URDF |
| Deck (top plate) height above `base_link` | 0.184 m | URDF `default_mount` |
| Centre of mass height, static tip-over angle | **not measured** | `experiments/20261007_jackal_outdoor_s3/measurements.csv` (empty) |
| Compare: paper Warthog | ~1.5 m long, "half-ton", 1.5 m/s | paper §III-A |

Consequence: the paper's 1.5 m patch is the **Warthog's** footprint; it is ~3.5× the Jackal's length.

## 2. Sensors (rates measured in the recordings, `results/20261012_session_readings/READINGS.md`)

| Sensor | Topic (namespace `/j100_0751/`) | Rate | Notes |
|---|---|---|---|
| IMU (raw accel + gyro) | `sensors/imu_0/data_raw` | **50 Hz** | Nyquist 25 Hz → Mz band **1–20 Hz** (paper 1–30 Hz, 100 Hz Xsens) |
| IMU orientation | `sensors/imu_0/data` | 50 Hz | fusion source unknown; `imu_0_link` has two TF parents (odom, chassis_link) |
| Wheel odometry | `platform/odom`, `platform/odom/filtered` | 50 Hz | cannot see wheel slip |
| Motor drivers (current L/R) | `platform/motors/feedback` | 50 Hz | motor energy = V_batt × (I_L + I_R) |
| Battery V and total current | `platform/mcu/status/power` | **1 Hz** | paper Mp source (paper: 10 Hz) |
| BMS (V, %, charge) | `platform/bms/state` | 1 Hz | ∫I dt is 2.1–3.4× the BMS charge drop → absolute scale not validated (`results/20261011_energy_audit/`) |
| GPS | `sensors/gps_0/fix`, NMEA | fix 3–10 Hz | **plain GPS (quality 1), never RTK**; receiver σ ±3.8 m; vs odometry 1.6–2.2 m median over 60 s; gaps up to 33 s |
| Front camera Intel RealSense D435 | `sensors/camera_0/color/image_raw/compressed`, `depth/image_rect_raw/compressedDepth` | colour 30 Hz, depth 15 Hz | 640 × 480, fx 608, fy 607 px; colour stamps 34–45 ms early vs IMU |
| D435 mount | — | — | **0.452 m** above ground, pitch **3.7° up**, roll −0.85°, from the depth ground plane (`config/field/camera/j100_0751_d435_mount_DEPTH_20261011.json`); tape/chessboard **not measured** |
| LiDAR Velodyne VLP-16 | `sensors/lidar3d_0/velodyne_packets` | 9.9 Hz | URDF puts it at `base_link` origin (mount not measured); points via `scripts/field/convert_velodyne_packets.sh` |
| Joystick command | `joy_teleop/cmd_vel` | ~18–40 Hz | v_ref; PS4 controller, normal-mode max ≈ 0.60 m/s |

Front-camera ground resolution (one image row): 0.4 cm at 1 m, 1.5 cm at 2 m, 9.4 cm at 5 m, 37.9 cm at 10 m.
Drone (DJI Mini 5, session 3): ≈ 1.3 cm/px everywhere (paper: 0.37 cm/px at 10 m).

## 3. Power and driving (measured)

| Item | Value | Source |
|---|---|---|
| Idle power (motors on, parked) | **56–59 W** | `results/20261012_battery_energy/PATHS.md` |
| Driving power at ~0.53 m/s | 83–132 W per path | same |
| Driving energy (idle removed) | asphalt **48–94 J/m**, grass **95–139 J/m**, mixed s3 79–122 J/m | same |
| Battery vs motor energy per path | r = 0.998, same total | same |
| Driving speed | joystick, median **0.53–0.54 m/s**, max 1.19 m/s (one speed only) | session readings |
| Battery voltage in use | 28.8 V (full) … 24.5 V under load (low-battery warning at 24.88 V) | session notes |
| Largest tilt seen | pitch 26.8°, roll 21.2° (s3 R1) | `experiments/20261007_jackal_outdoor_s3/SESSION_NOTES.md` |

## 4. Sessions and paths (what the operator drove)

All three sessions are on the **same campus area**: session 3 drove multiple paths over several surfaces; sessions
1 and 2 drove the **same asphalt (s1) and the same grass (s2)** that session 3 also covers (operator, 2026-10-11/12).
So s1/s2 vs s3 is a **different-day, same-place** test, never a new-site test.

| Session | Date | Recording | Paths (≥ 10 m) | Surfaces (dataset v5 patches) | Drone |
|---|---|---|---|---|---|
| s1 | 26 Sep | `datasets/field/20260926_jackal_outdoor_s1/clean_v1` | 5 (passes P1, P2 + motion stretches), 291 m | asphalt 765 | no |
| s2 | 4 Oct | `.../20261004T215917Z_..._s2_grass_gravel_clean_v1` (name says gravel; content is **grass only**, sloped) | 5 (P1–P5, out/back on one strip), 221 m | grass 351 | no |
| s3 R1 | 7 Oct | `.../20261007T212358Z_..._s3_clean_v1` | 5 long stretches with turns and loops (M1–M6), 838 m | asphalt 346, gravel packed 130, concrete 74, transition 64, gravel loose 57, grass 26 | yes (DJI Mini 5) |
| s3 R2 | 7 Oct | `.../20261007T220054Z_..._s3_clean_v1` | 1 stretch, 163 m | grass 255 | yes |

Per-path battery energy: `results/20261012_battery_energy/paths.csv`. Paths in s2 alternate direction on a slope
("back" is uphill and draws ~20 W more).

## 5. Not measured yet (to do on a field day)

- Camera height and tilt with tape or a chessboard (only the depth estimate exists).
- Centre of mass height / static tip angle; LiDAR mount.
- Battery % and voltage at full charge, start and end with a wall Wh meter (to validate absolute energy).
- RTK or cone markers visible from the drone (positions are odometry + drone tracking, ~2 cm in s3 video).
- A second speed (only ~0.54 m/s was driven); a new site ≥ 200 m away; tall vegetation.
