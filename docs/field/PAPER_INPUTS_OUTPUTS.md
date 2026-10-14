# What the paper needs from the Jackal — inputs and outputs (READ FIRST)

Source: the supervisor's input/output list (user, 2026-10-01), approved as decision D-016. Full plan in repo
`mrknowZ/Resource_aware_robotics_SAFiR_Lab`, branch `main`: `docs/plans/TRAJECTORY_OUTCOME_PLAN_2026-10-01.md`.
Copies of this file are on the field laptop (`~/field_data_log/`, repo `docs/field/`) and on the robot
(`~/field_data/`). Written 2026-10-04 during outdoor session 2.

## The model
For **one robot with fixed sensors**, before driving: a model f gets the **drone view of an area** and a **reference
trajectory** and predicts what driving that trajectory will **cost** and how **risky** it is. A planner uses f to choose
between candidate paths. Prediction is per 2.5 m segment (labels also per 1.5 m patch, Fortin et al.), summed along
the path.

Flowchart (inputs → model f → outputs → frontier utility, with measured training labels and current status):
[`docs/diagrams/11_supervisor_io_flow.png`](../diagrams/11_supervisor_io_flow.png) (source `.mmd`). Since 2026-10-13 (D-017) f is the
per-frontier predictor of the resource-aware explorer (`docs/plans/RESEARCH_SCOPE.md`).

```
INPUTS                                    OUTPUTS (per trajectory, and per segment)
1 UAV aerial view (drone nadir)           time T (s)
2 reference trajectory x_ref(t), v_ref ─► f ─► energy E (J, battery)
3 robot (fixed: this Jackal)              discovered area A (m2)
4 sensors (fixed)                         traversability: vibration Mz, bumpiness Momega, speed loss dV
                                          risk: closest obstacle d_min, tip-over
```

## Inputs → what to record on the real Jackal (j100_0751)
| Input | How it is obtained | ROS topic / file |
|---|---|---|
| 1 UAV aerial view | drone camera straight down, ONE fixed altitude (15–20 m), whole strip + cones in view; plus one clean still per strip with no robot | drone video/photo files (not ROS); UTC sync shot |
| 2 reference trajectory | human drives: commanded speed = v_ref; x_ref = taped straight lane with cones at both ends and every 5 m | `/j100_0751/joy_teleop/cmd_vel`, `/j100_0751/platform/cmd_vel_unstamped`; tape length in the pass log |
| 3 robot (fixed) | Jackal J100, skid-steer. Never mix robots in one model | geometry for tip-over: track width, wheelbase, deck height, CoM height |
| 4 sensors (fixed) | IMU 50 Hz, VLP-16 10 Hz, RealSense D435 (no IMU), GNSS (`gps_0`, standalone NMEA), battery/BMS 1 Hz | see outputs |

## Outputs → measured label → ROS source
| Output | Measured label | Source topics |
|---|---|---|
| Time T | end − start of each pass / segment (s) | header stamps; pass log `passes_log.csv` |
| Energy E | ∫ V·I dt from the battery (J) = idle power × T + driving energy; also motor energy V_batt × (I_left + I_right) | `/j100_0751/platform/mcu/status/power` (V[0] battery, I[0] total, 1 Hz), `/j100_0751/platform/bms/state` (1 Hz), `/j100_0751/platform/motors/feedback` (per-side current, 50 Hz). 2-min idle at start/end of every session |
| Vibration Mz | ln(1 + band power) of vertical acceleration, 1–20 Hz (IMU is 50 Hz; paper used 1–30 Hz) | `/j100_0751/sensors/imu_0/data_raw` |
| Bumpiness Momega | roll/pitch-rate norm | `/j100_0751/sensors/imu_0/data_raw` (gyro) |
| Speed loss dV | v_ref − v_real; v_real = TRUE ground speed. Wheel odometry cannot see slip, so use the drone-video cone track and GNSS | cmd_vel; drone video; `/j100_0751/sensors/gps_0/fix`; `/j100_0751/platform/odom` (wheel speed only) |
| Discovered area A | 0.5 m ground cells first seen by the LiDAR within range R | `/j100_0751/sensors/lidar3d_0/velodyne_packets` (convert to points offline) |
| Risk: obstacle d_min | closest LiDAR return above the ground (m) | velodyne_packets; place 1–2 cones/boxes 1–2 m beside a strip for some passes |
| Risk: tip-over | max roll/pitch ÷ static tip angle; peak roll/pitch rate | `/j100_0751/sensors/imu_0/data` (orientation) + data_raw (gyro); robot geometry |
| Front view (Fortin baseline) | front camera patches | `/j100_0751/sensors/camera_0/color/image_raw/compressed`, depth `compressedDepth`, camera_info; camera tilted down, height/pitch measured |

## Session protocol (per supervisor plan, Step 7)
- Surfaces: grass, gravel, asphalt reference; a **slope** pass; a pass **beside an obstacle** at a safe distance.
- Straight 20–50 m strips, tape-measured, cones at ends and every 5 m; ≥ 3 passes each direction.
- **Three speeds per lane: ≈ 0.5 / 0.9 / 1.3 m/s.** Session 1 was only 0.54 m/s.
- 2-min idle (motors on, parked) at start and end; a drone/robot/phone **UTC sync event** at start and end.
- Keep slow, stuck and turning segments: they are outcomes. Flag them, don't drop them.
- Record on the robot. Never record raw images or lidar points (session 1: 137 GB in 46 min).

## Safety (absolute)
A human drives with the PS4 joystick. An AI agent never publishes to cmd_vel/joy/teleop, never sends Nav2 goals, and
never changes controllers, motors, e-stop or robot config. It writes the commands for the human. It never deletes,
moves or overwrites recordings.

## Known facts (verified 2026-10-04)
- Power and BMS are only 1 Hz. Per-side motor current (50 Hz) × V_batt tracks the drive current (r = 0.80, ratio 0.97 on session 1).
- BMS current is positive when discharging.
- GPS `gps_0` is standalone (σ ≈ 3.8 m), so it is not enough for 1.5 m patches; use cones visible from the drone.
- The robot clock drifts (3.49 s behind the laptop on 10-04, no NTP). Sync before every session.
- `imu_0_link` has two TF parents (odom via Madgwick, chassis_link via URDF). Camera pose is not in TF; measure it.
- Session 1 (2026-09-26): asphalt only, 3 passes at 0.54 m/s, no drone. Bag only on the robot:
  `~/field_data/20260926_outdoor_s1/.../bag`. Cleaned copy: GitHub release `field-outdoor-s1-20260926`.
