# Reimplementation Plan: UAV-Assisted Self-Supervised Terrain Awareness

Target paper: J.-M. Fortin, O. Gamache, W. Fecteau, E. Daum, W. Larrivee-Hardy,
F. Pomerleau, P. Giguere, "UAV-Assisted Self-Supervised Terrain Awareness for
Off-Road Navigation", ICRA 2025 (arXiv:2409.18253v2). Northern Robotics
Laboratory, Universite Laval.

Status: proposed plan, not started. Requires the user decisions in section 8.
Environment target is HERCULES only (D-012). This document does not change the
official phase status.

---

## 1. What the paper actually does

The paper is NOT a frontier-exploration method. It is an aerial-prior
traversability predictor plus a shortest-cost-path planner. Pipeline:

1. Data collection. A ground robot (half-ton Clearpath Warthog, ArUco marker on
   its roof) drives straight at a constant 1.5 m/s while a gimbal-stabilised
   drone (DJI Mavic 3E) hovers about 10 m directly above it and films the
   ground at 4K/30fps. UGV sensors: ZED X stereo camera 5 Hz, Xsens MTi-30 IMU
   100 Hz, main-battery current and voltage 10 Hz, RTK GNSS 5 Hz. Clocks synced
   by PTP; drone synced by hand.

2. Patch extraction. Points of interest are taken every 30 cm along the RTK
   path; turning segments are dropped using wheel odometry. At each point a
   1.5 m x 1.5 m patch (about the robot footprint) is cut from two sources:
   - Aerial: cropped from the drone frame using a flat-ground assumption, a
     constant ground sampling distance recovered from the known marker
     perimeter (1.4 m), rotated to the robot heading, resized to 256x256.
   - Ground BEV: the UGV front camera projected to bird's-eye view using a
     chessboard-calibrated camera-to-base extrinsic and the IMU Madgwick
     roll/pitch, then the patch is cut at the point of interest.
   Repeated views of the same patch are pooled; one is sampled at random per
   training step.

3. Self-supervised labels, three scalar metrics per patch:
   - Vibration Mz = ln(1 + B), where B is the band power of the IMU z-axis
     acceleration between 1 and 30 Hz, from a Welch power spectral density over
     the window W = [t-alpha, t+alpha]. 2*alpha is the time to travel one robot
     length. A log transform and a positive shift balance the distribution.
   - Bumpiness Mw = norm of [omega_x, omega_y], the roll and pitch angular
     rates.
   - Power Mp = sum over [t-alpha, t+alpha] of I_b(t) * V_b(t) * dt, the
     electrical energy to travel one robot length.
   Each metric is smoothed with a discrete Gaussian, N(0, 0.5^2).

4. Predictor. One network per metric: ResNet18 backbone plus a 3-layer
   fully-connected head regressing a single value, sigmoid output, labels
   min-max normalised to [0, 1]. Training: RTX-3090, batch 256, learning rate
   5e-5, input 256x256 with min-max normalisation, 5-fold cross-validation,
   90/10 train/val. Real-time inference ran on a Jetson Orin AGX.

5. Local map and planning. At inference a sliding overlapping window over the
   aerial image produces a grid of patches; predictions are averaged per pixel
   into a local cost map for each metric. A path is planned with Dijkstra's
   shortest-path algorithm over that grid, cell cost equal to the predicted
   metric. Baseline is the shortest geometrically feasible path.

6. Results. Aerial patches beat ground patches by 21.37% RMSE overall and
   37.35% in high vegetation. Ground-camera prediction is only useful to about
   6 m ahead because projected pixel size grows with the square of distance.
   In the field demo the Mz-optimised path avoided a logpile, a puddle and a
   ground depression and drove more smoothly than the shortest path.

No code or dataset link is given in the paper text; check the NorLab site
before building the dataset tools.

---

## 2. Mapping the paper onto this stack

| Paper element | HERCULES / repo equivalent | Work needed |
|---|---|---|
| Warthog + ArUco marker | CPHusky in HERCULES, already bridged by `hercules_ros_bridge.py` | Georeference from the simulator's exact Husky and Drone poses instead of a marker; keep the projection math identical |
| DJI Mavic 3E hovering 10 m, nadir gimbal 4K | Drone1 (SimpleFlight) with `/drone/set_follow_husky` overhead tracking | Add a true downward (nadir) camera in `settings.json`; make follow altitude configurable to 10 m |
| ZED X front stereo | Husky `front_center` Scene camera, already published | Optional; only needed for the ground-vs-aerial ablation |
| Xsens MTi-30 IMU 100 Hz | AirSim IMU sensor | Enable an `Imu` sensor on Husky1 in `settings.json` and publish it from the bridge |
| Battery current and voltage 10 Hz | Not simulated by AirSim | Defer Mp; start with Mz and Mw. Add Mp later from a modelled energy proxy (repo `ml/energy_model`) |
| RTK GNSS 5 Hz, PTP sync | Simulator ground-truth pose and sim clock | Use `use_sim_time`, `publish_clock`; no marker, no manual sync |
| ResNet18 predictor, offline training | New code under `ml/traversability/` | PyTorch 2.10 + CUDA is already installed on the system Python |
| Sliding-window aerial inference | New ROS 2 package `aerial_prior` | Publishes a per-metric cost grid in the `map` frame |
| Dijkstra cost-grid planner | New ROS 2 package `aerial_terrain_planner` | Publishes `nav_msgs/Path`; baseline = uniform cost |
| Field path execution | Nav2 path-follow or a pure-pursuit node to `/cmd_vel` | Local costmap and collision checking keep safety authority (D-002, D-011) |

Scope note. This paper sits at project Phases 3 to 5 (aerial imagery, global
traversability, energy), not Phase 6 frontier exploration. `AGENTS.md` still
says "Phase 1 only"; the recent commits and D-012 show the user has redirected
to HERCULES and this reimplementation, which this plan follows. Worth a short
confirmation and a decision-log entry.

---

## 3. New components and ROS 2 interfaces

- `settings.json` (AirSim): SimMode Hero, Husky1 with lidar + IMU, Drone1 with
  lidar + forward camera + new nadir camera, drone spawn offset small.
- `resource_aware_bringup` (extend existing):
  - `hercules_ros_bridge.py`: also publish Husky IMU (`sensor_msgs/Imu`) and
    the drone nadir image + `camera_info`; publish drone pose already done.
  - new `data_collection.launch.py`: bridge + overhead-follow + rosbag record
    of the topics below.
- New package `terrain_dataset_tools` (pure Python, no ROS node at runtime):
  - trajectory resampling to 30 cm, turn rejection by yaw rate;
  - label computation Mz, Mw, (Mp later) with the paper's formulas;
  - aerial and ground BEV patch extraction to 256x256 at fixed GSD;
  - dataset writer: image folders + `labels.csv` + spatial 5-fold split.
- New package `aerial_prior` (ROS 2):
  - in: `/drone/camera/downward/image_raw`, `/drone/camera/downward/camera_info`,
    drone odom, TF.
  - out: `/aerial_prior/cost/mz`, `/aerial_prior/cost/mw` as
    `nav_msgs/OccupancyGrid` (or `grid_map_msgs/GridMap`) in `map`.
  - params: model path, GSD, window size and stride, altitude, validity gate.
- New package `aerial_terrain_planner` (ROS 2):
  - in: a chosen cost grid, `/goal_pose`, Husky pose, optional lidar/octomap
    obstacle inflation.
  - out: `nav_msgs/Path` on `/plan`, plus `/plan_baseline` for the uniform-cost
    reference.
  - algorithm: Dijkstra or A* on the grid, cell cost = predicted metric,
    optional hard obstacle mask from the local map.
- Execution: reuse Nav2's controller in a follow-path configuration, or a small
  `pure_pursuit_follower` node publishing `/cmd_vel`. Decision in section 8.
- `ml/traversability/`: training, evaluation, export (TorchScript or ONNX),
  5-fold cross-validation, optional aerial-vs-ground ablation.

Recorded topics for the dataset bag: Husky odom, Husky IMU, Husky front image,
Drone odom, Drone nadir image + camera_info, `/tf`, `/tf_static`, `/clock`.

---

## 4. Milestones, smallest working change first

1. Sim bring-up: Husky + drone + nadir camera + IMU enabled, RViz shows lidar,
   both odometries, the map, and the two camera streams. Extends the run plan
   already delivered.
2. Scripted or waypoint drive at 1.5 m/s on the rough-terrain map, drone
   following overhead at 10 m, record the dataset bag.
3. Offline labels: compute Mz and Mw, plot them against the raw IMU signal to
   confirm the windows and filters match the paper.
4. Patch extraction: aerial and ground BEV patches at the same points of
   interest; visual overlay check of patch-to-label alignment.
5. Train the ResNet18 predictor for Mz, then Mw; report 5-fold RMSE.
6. `aerial_prior` node: live per-pixel cost map from the drone image, shown in
   RViz over the same area.
7. `aerial_terrain_planner`: Dijkstra path on the Mz grid plus the uniform-cost
   baseline path, both shown in RViz.
8. Closed loop: execute the planned path on the Husky under visible RViz
   supervision, Nav2 or pure pursuit, with the local safety layer active.
9. Comparison experiment: optimised path vs baseline path, metrics in section
   6, several start-goal pairs and seeds, written up under `experiments/`.
10. Later: add Mp from a modelled energy proxy; move to a photorealistic rural
    environment; run the aerial-vs-ground ablation to check the 21% trend.

---

## 5. Environment

Only Blocks and DynamicObjects exist today. `unreal_create_rough_demo.py` is a
low-fidelity stand-in (hills, scattered boulders, a buried depression).

- Start on the rough-terrain stand-in to validate the whole pipeline quickly.
- For the real evaluation, import a photorealistic rural or forest environment
  (Unreal Fab, or Cesium via `install_cesium.sh`) with distinct terrain types
  that mirror the paper: track, gravel, tall vegetation, a depression, an open
  field. This is the heavier option and a user decision.

---

## 6. Experiment design

- E1, prediction accuracy. 5-fold RMSE of Mz and Mw on held-out patches, broken
  down by terrain type. If the ground BEV branch is built, repeat with ground
  patches and report the aerial-minus-ground gap; the paper's trend is aerial
  better, larger in vegetation.
- E2, path quality. For matched start-goal pairs on an unseen part of the map:
  metric-optimised path vs shortest feasible path. Primary metric: realised Mz
  and Mw integrated along the executed trajectory. Secondary: path length,
  mission time, command-velocity smoothness, number of safety interventions,
  success or failure, energy proxy when available.
- Record every run with the fields in `AGENTS.md` (date, commit, simulator,
  environment, planner, parameters, path length, time, coverage or goal
  distance, energy, CPU, GPU, RAM, temperature, result, notes). Failed and
  aborted runs are recorded too.

---

## 7. Constraints respected

- HERCULES only, Gazebo frozen (D-012).
- Classical planner and interpretable metrics; no RL (D-001). The paper is
  already classical.
- Local perception and Nav2 keep immediate safety authority (D-002); the
  aerial cost map only shapes the global path.
- Aerial data is an uncertain prior with a validity gate and a local-only
  fallback (D-003).
- No change to the NVIDIA or CUDA stack. GPU use for training needs explicit
  approval (D-008); see section 8.
- No file over about 4 GB on the FAT32 secondary disk (D-009); bags and patch
  sets are split or kept on the NVMe.
- Visible RViz supervision for any simulated motion (D-011).

---

## 8. Decisions needed from the user

1. GPU for training. PyTorch 2.10 with CUDA 12.8 is installed and reports the
   RTX PRO 6000 available. D-008 lists GPU "use" as needing approval. Approve
   GPU training, or require CPU-only (ResNet18 on about 7500 patches is
   feasible on CPU but slow)?
2. Power metric Mp. AirSim has no battery model. Acceptable to ship the first
   version with Mz and Mw only and add Mp later from a modelled energy proxy?
3. Environment. Rough-terrain stand-in first, then invest in a photorealistic
   rural or forest map for evaluation? Or go straight to a photoreal map?
4. Execution controller. Nav2 in follow-path mode, or a lightweight
   pure-pursuit node publishing `/cmd_vel`?
5. Vibration fidelity. CPHusky in AirSim may not reproduce a realistic IMU
   vibration signature. Accept this as a methods reproduction, or first run a
   short check of the simulated IMU response over the rough terrain?
6. Georeferencing. Use the simulator's exact poses (recommended, simpler and
   exact), or render an ArUco marker on the Husky and recover scale from it to
   stay faithful to the paper?

---

## 9. Decision-log entries to add once confirmed

- Planner: Dijkstra over a predicted-metric cost grid; execution by Nav2 or
  pure pursuit; Nav2 keeps safety authority.
- Georeferencing method (sim poses vs marker).
- Mp deferred to a modelled energy proxy; first release uses Mz and Mw.
- Environment progression.
- GPU use for training (records the D-008 approval).
