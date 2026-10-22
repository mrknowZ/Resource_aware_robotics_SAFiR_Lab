# Inputs and outputs — the project contract (READ FIRST)

**Project:** *Resource-Aware Off-Road Robotic Exploration Using Aerial Traversability Priors.*
**Fixed by the user on 2026-10-21 (decision D-018): exactly these 4 inputs and 5 outputs, not more and not less.**
It refines the supervisor's list of 2026-10-01 (D-016). Since D-017 (2026-10-13) the model below is the per-frontier
predictor of the resource-aware explorer (`docs/plans/RESEARCH_SCOPE.md`).
Flowchart: [`docs/diagrams/11_supervisor_io_flow.png`](../diagrams/11_supervisor_io_flow.png) (source `.mmd`).

## The model
Before driving, a model f gets the **UAV aerial view** of the area and a **reference trajectory** for one fixed robot
with fixed sensors. It predicts what driving that trajectory will cost and how risky it is. The explorer runs f on
every candidate frontier path and picks one. Prediction is per 2.5 m segment, summed along the path.

```
INPUTS                                         OUTPUT METRICS (per segment, summed along the path)
1 UAV aerial view                              1 time T (s)
2 robot type (kinodynamics)  — fixed     ─► f ─► 2 energy use E (J) and the remaining battery after it (SoC)
3 sensor configuration       — fixed           3 discovered area A (m²)
4 trajectory reference (x, ẋ)                  4 traversability: IMU vibration, and Δv = v_ref − v_real
                                               5 risk: closest obstacle d_min (LiDAR), tip-over (gyro)
```

## Inputs
| # | Input | Simulation (HERCULES, Husky) | Real robot (Jackal j100_0751) |
|---|---|---|---|
| 1 | **UAV aerial view** | The 80 m drone survey from one flight: colour photo `top_scene.png` and depth image `top_depth.npy` (`scripts/survey_topview.py`). Everything the planner knows about terrain comes from it: the surface map, the height map (`results/20261015_explorer/world.npz`) and image features of the patch under each segment. | DJI Mini 5 Pro nadir video or stills at one fixed altitude. No depth camera, so no height map yet (`results/20261020_photo_heightmap/`: a height map from the photo alone has the shape but not the slope). |
| 2 | **Robot type (kinodynamics), fixed** | Simulated CPHusky: 500 kg chassis, speed cap 0.85 m/s. The energy model uses the real Husky A200 specification (50 kg, `ml/energy/drive_power.py` `HUSKY_A200_DRIVE`). Details: `docs/reference/HUSKY_SIM_REFERENCE.md` | Jackal J100, skid-steer (`docs/field/JACKAL_REFERENCE.md`). Never mix robots in one model. |
| 3 | **Sensor configuration, fixed** | Husky LiDAR 16 channels, IMU, poses; drone camera 60° FOV and depth camera (`simulation/hercules/uav_husky/config/pilot_leader_follower.json`) | IMU 50 Hz, VLP-16 10 Hz, RealSense D435, GNSS, battery/BMS 1 Hz |
| 4 | **Trajectory reference (x, ẋ)** | x = the candidate path polyline (grid path to the frontier), or the planned lane; ẋ = v_ref (planned speed) | x = taped lane or planned route; ẋ = commanded speed from `joy_teleop/cmd_vel` |

Inputs 2 and 3 are constants: one model per robot and sensor set.

## Output metrics
| # | Output | Definition (measured label) | Label in simulation (code) | Label on the Jackal (topic) | Predicted today by the explorer (`ml/exploration/planner.py` `path_outcomes`) |
|---|---|---|---|---|---|
| 1 | **Time T** | end − start of the segment (s) | `scripts/trajectory_outcomes.py` t0/t1 | header stamps | T = length / v_ref |
| 2 | **Energy use E and remaining battery** | battery energy over the segment (J). The remaining battery (state of charge, SoC) after the trajectory equals the start SoC minus the use. | **Modelled**: `scripts/sim_battery.py` (Husky A200 battery model from the driven poses) → `E_model_J`, `soc` | ∫V·I dt from `/platform/mcu/status/power`; SoC from `/platform/bms/state` | modelled E from slope and surface; B4 keeps the remaining allowance ≥ E(go) + E(return) + reserve |
| 3 | **Discovered area A** | new 0.5 m ground cells first seen by the LiDAR within 15 m (m²) | `trajectory_outcomes.py` `area_new_m2`; live map `ml/exploration/live_map.py` | velodyne_packets, offline | ray cast 15 m around the **goal waypoint only** (`explorer.py` line 52); the measured area is counted along the whole path |
| 4 | **Traversability** | (a) IMU vibration: Mz = ln(1 + band power of vertical acceleration); (b) Δv = v_ref − v_real (true ground speed) | (a) Mz, IMU, 1–15 Hz; (b) `dv` | (a) `imu_0/data_raw`, 1–20 Hz (50 Hz IMU); (b) v_real from the drone track or GNSS (wheel odometry cannot see slip) | (a) per-surface Mz table × length; (b) **not predicted** (T assumes v_ref) |
| 5 | **Risk** | (a) d_min: closest LiDAR return above the ground (m); (b) tip-over from the gyro: peak roll/pitch rate, and max roll/pitch vs the robot's static tip angle | (a) `d_min` (LiDAR); (b) `w_peak` (gyro) and roll/pitch | (a) VLP-16; (b) `imu_0/data_raw` gyro + `imu_0/data` orientation; robot geometry | (a) clearance to tree/water cells on the survey map, not LiDAR; (b) max height-map slope against the 15° gate, a proxy; used as a **hard gate**, never traded off |

## Not inputs or outputs
These are intermediate steps or measurements behind the items above. Do not report them as extra inputs or outputs:
- **Intermediate representations of input 1:** surface map, height map, image features (ResNet18, DINOv2, DINOv3),
  image patches.
- **Derived measurements behind the outputs:** Mz (output 4a); Mω, roll and pitch (output 5b); grade; wheel or motor
  energy (output 2).
- **Run-level logs:** compute (CPU, GPU, RAM, temperature) is logged per run by the resource monitor
  (`scripts/monitoring/`). It is not a per-frontier output of f.

## How the explorer uses the outputs
```
U(f) = w_A·A(f) − w_T·T(f) − w_E·E(f) − w_V·Trav(f)
choose f* = argmax U(f), subject to: risk R(f) passes the hard gate (d_min, tip-over),
            the path is feasible, and the remaining battery ≥ E(go) + E(return) + reserve
```
Policies: B1 = area per metre (geometry only), B3 = B1 + aerial risk gate, B4 = utility + return reserve
(`ml/exploration/explorer.py`).

## Open gaps (2026-10-21, simulation; nothing here is a Jackal result)
- **Area:** predicted from the goal waypoint, but measured along the path. The measured area was higher on 5/5 legs
  (`results/20261019_live_map/`).
- **Δv:** not predicted. In the Lake readings the controller held speed (sd 0.05 m/s), so no signal.
- **d_min and tip-over:** the explorer uses map proxies (cell clearance, height-map slope), not LiDAR or gyro
  predictions.
- **Energy:** modelled. Absolute battery energy is not validated (energy audit M6 PARTIAL).
- **Per-segment predictor:** height map + speed beats speed for E (86 vs 141 J) and Mz. Area, d_min and tip-over gave
  no signal from a 4 m patch (`results/20261020_predictor_dem/RESULTS.md`).

## Jackal field recording (for the outputs above)
- **Surfaces:** grass, gravel, an asphalt reference; one **slope** pass; one pass **beside an obstacle** at a safe
  distance.
- **Lanes:** straight 20–50 m strips, tape-measured, with cones at both ends and every 5 m; ≥ 3 passes each direction;
  three speeds ≈ 0.5 / 0.9 / 1.3 m/s.
- **Idle and sync:** 2 min idle (motors on, parked) at start and end; a drone/robot/phone UTC sync event at start and
  end.
- **Keep hard segments:** slow, stuck and turning segments are outcomes. Flag them, never drop them.
- **Record on the robot:** never record raw images or LiDAR points (session 1 produced 137 GB in 46 min).

**Safety (absolute):** a human drives with the joystick. Software never publishes to cmd_vel, joy or teleop, never sends
Nav2 goals, and never changes controllers, motors, e-stop or robot configuration. It writes the commands for the human.

**Known facts (verified 2026-10-04):**
- Power and BMS publish at only 1 Hz. Per-side motor current (50 Hz) × V_batt tracks the drive current (r 0.80).
- BMS current is positive when discharging.
- `gps_0` is standalone (σ ≈ 3.8 m), so use cones visible from the drone.
- The robot clock drifts and has no NTP; sync before every session.
- `imu_0_link` has two TF parents; the camera pose is not in TF.
