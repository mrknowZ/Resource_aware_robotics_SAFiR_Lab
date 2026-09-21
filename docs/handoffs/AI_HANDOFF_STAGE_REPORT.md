# AI Assistant Briefing & Stage Handoff: UAV-Assisted UGV Traversability & Resource-Aware Exploration

## 1. PROJECT OBJECTIVE & RESEARCH FOUNDATION
You are working on the **Resource-Aware Off-Road Exploration** project at the SAFiR Lab.
The active research milestone is the reproduction and extension of:
* **Reference Paper**: J.-M. Fortin et al., *"UAV-Assisted Self-Supervised Terrain Awareness for Off-Road Navigation"*, ICRA 2025 (arXiv:2409.18253).
* **Core Idea**: A UAV (drone) flies overhead capturing nadir (downward-facing, 90° pitch) aerial images of the terrain ahead. A ground vehicle (UGV, Clearpath Husky/Jackal) drives the path, recording IMU and odometry. From the UGV sensors, self-supervised terrain cost metrics are computed:
  1. $M_z$: Vertical acceleration/jerk vibration metric (via Welch Power Spectral Density).
  2. $M_\omega$: Roll/pitch angular velocity bumpiness metric.
  3. $M_p$: Power/energy consumption (voltage × current, on physical Jackal).
* **Downstream Learning Task**: Train a computer vision model (ResNet18 baseline and DINOv2/v3 foundation model in `ml/`) to predict terrain traversability costs directly from overhead aerial patches, enabling resource-aware path planning.

---

## 2. REPOSITORIES & WORKSPACE PATHS
* **Main Research Repo**: `/home/holetown/resource_aware_exploration`
  * Git Remote: `git@github.com:mrknowZ/Resource_aware_robotics_SAFiR_Lab.git` (branch: `main`, synced with LFS).
  * `ml/`: Model training, patch extraction, and `ml/terrain_costs/labels.py` (implements Welch PSD $M_z/M_\omega$).
  * `ros2_ws/`: ROS 2 Humble workspace with `resource_aware_bringup`.
  * `scripts/`: Operational tools (`record_jackal_outdoor.sh`, `sync_to_jackal.sh`, `hercules_teleop.py`).
  * `docs/`: Experiment protocols, architecture logs, and data management specs.
* **Simulator Core**: `/home/holetown/hercules_ws/HERCULES`
  * Built on Cosys-AirSim 2.0.0 and Unreal Engine 5.2.1.
  * Project File: `/home/holetown/hercules_ws/HERCULES/Unreal/Environments/Blocks/Blocks.uproject`
  * Engine Binary: `/home/holetown/hercules_ws/UE_5.2/Engine/Binaries/Linux/UnrealEditor`
* **Physical Hardware**:
  * Clearpath Jackal J100 (`j100-0000`, Onboard IP: `192.168.131.1`).
  * Sensors: Velodyne VLP-16 LiDAR (`192.168.131.25`), Intel RealSense D435 (`camera_0`), IMU, Wheel Encoders.
  * Clearpath configuration: `/etc/clearpath/robot.yaml` and `~/clearpath/robot.yaml`.

---

## 3. CURRENT STAGE & WHAT HAS BEEN COMPLETED
1. **Simulation Coordination Fixed**:
   * Fixed UAV yaw spinning bug: Added `abs(vel) > 0.05` deadband and `hoverAsync()` in `hercules_ros_bridge.py`.
   * Teleop script (`scripts/hercules_teleop.py`) no longer floods Twist at 20 Hz.
   * Spawn coordinates set to floor level in `pilot_leader_follower.json` and `settings.json` (`Husky1 Z: 0`, `Drone1 Z: -1.0`).
2. **Turnkey Multi-Robot Stack**:
   * Available at `~/resource_aware_exploration/run_uav_husky_simulation.sh`.
   * Bridges Drone1 (forward camera `0`, nadir camera `3`), Husky1 (forward camera `front_center`, 16ch LiDAR), and RViz2 mapping.
3. **Physical Jackal Readiness**:
   * Turnkey outdoor recorder with ring buffer created at `scripts/record_jackal_outdoor.sh`.
   * Fast sync script created at `scripts/sync_to_jackal.sh` (skips heavy Unreal caches).
   * Full field deployment checklist documented at `docs/JACKAL_OUTDOOR_SENSOR_TRIAL_PLAN.md`.
4. **Physics Instability Diagnosed & Patched**:
   * **Root cause of CPHusky tumbling/falling**: In `Blocks/Config/DefaultEngine.ini`, `bSubstepping` was `False` and `MaxDepenetrationVelocity` was `0.000000` (unbounded infinite force on contact!).
   * **Fix applied**: Enabled substepping (`bSubstepping=True`, `MaxSubstepDeltaTime=0.01`, `MaxSubsteps=10`) and capped `MaxDepenetrationVelocity=100.0` (1 m/s).
5. **Terrain Map Accessibility**:
   * Copied native procedural rough-terrain maps (`HerculesHillyTerrainDemoV2.umap`, `HerculesRoughTerrainDemo.umap`) into `Blocks/Content/Maps/` so they are immediately visible in Unreal's `File → Open Level...`.

---

## 4. CRITICAL PITFALLS & ARCHITECTURAL DECISIONS

### Pitfall A: Cesium Google 3D Tiles vs. Ground Vehicle Physics
* **Why Cesium fails for UGV driving**: Cesium streams 3D tile meshes asynchronously over HTTP. On Frame 0, the collision mesh under the robot does not exist yet; the vehicle falls through the void. Furthermore, UE5 Chaos physics raycasts against non-manifold photogrammetry triangles create erratic normals, causing wheels to jitter or launch.
* **The Rule**:
  * **For Aerial-only exploration**: Cesium works cleanly with `Drone1` (flight dynamics do not require wheel friction).
  * **For Traversability training ($M_z, M_\omega$)**: **DO NOT USE LIVE CESIUM TILES**. Use native Unreal landscape maps (`HerculesHillyTerrainDemoV2`). These maps have pre-baked, static collision meshes with hills, bumps, and slopes that produce clean, physically valid IMU vibration data.

### Pitfall B: CPHusky / AirSim API Constraints
* **Never call `simSetVehiclePose` or `reset` on Husky1 at runtime**: This triggers an instant SIGSEGV null-pointer dereference in `SkidVehiclePawnSimApi::updateRenderedState`.
* **Husky Driving Authority**: Drive via native Unreal keyboard (`W/A/S/D`) in the viewport with mouse captured (`Shift + F1`), or use ROS 2 velocity commands via `hercules_ros_bridge.py`.

---

## 5. YOUR IMMEDIATE NEXT STEPS (ROADMAP)

1. **Verify Live Simulation on Rough Terrain**:
   * Open Unreal Editor with map `/Game/Maps/HerculesHillyTerrainDemoV2`.
   * Press **Play (►)**. Confirm the Husky sits stably on the hills and Drone1 hovers overhead.
   * Start ROS 2 bridge: `ros2 launch resource_aware_bringup hercules_multi_robot.launch.py launch_rviz:=true`.
   * Drive Husky across the hills while Drone1 tracks overhead (`y` in teleop).
2. **Execute Pilot Synchronized Data Collection**:
   * Run the multi-vehicle data collector in `HERCULES/PythonClient/hero/data_collection/hercules_multi_vehicle_data_collector.py` or record a ROS 2 bag.
   * Topics to record: `/hercules/drone/nadir/image_raw`, `/hercules/husky/imu`, `/hercules/husky/odom`.
3. **Compute Self-Supervised Labels**:
   * Feed recorded Husky IMU linear accelerations ($a_z$) and angular velocities ($\omega_x, \omega_y, \omega_z$) into `ml/terrain_costs/labels.py` (`compute_mz` and `compute_momega`).
   * Verify that the rough terrain produces non-trivial variance in the vibration metrics.
4. **Aerial Patch Extraction & Model Training**:
   * Implement patch extraction in `ml/aerial_features/` to crop the $w \times w$ meter terrain patch corresponding to where the UGV drove.
   * Pair the cropped image patches with their computed $(M_z, M_\omega)$ ground truth.
   * Train the baseline ResNet18 and DINOv2 feature regressors in `ml/traversability/`.
