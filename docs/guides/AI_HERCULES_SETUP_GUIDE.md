# AI Agent Briefing: HERCULES Multi-Robot Simulation & ROS 2 Architecture

> Scope update (2026-09-14): [../plans/RESEARCH_SCOPE.md](../plans/RESEARCH_SCOPE.md) governs the active paper/DINO workstream; [../status/CURRENT_STATUS.md](../status/CURRENT_STATUS.md) distinguishes current evidence from historical notes. Earlier phase restrictions and proposed architecture below are retained as historical context, not active scope.


You are assisting on the **Resource-Aware Off-Road Exploration** research project at SAFiR Lab.
This document provides complete instructions, architecture context, and operational commands for running and developing the multi-robot simulation stack.

---

## 1. System Environment & Repositories

* **OS**: Ubuntu 22.04 LTS (x86_64), NVIDIA GPU
* **ROS 2**: Humble (`source /opt/ros/humble/setup.bash`)
* **Python**: 3.10 (virtual environment at `/home/holetown/hercules_ws/herculesvenv`)
* **Unreal Engine 5.2.1**: `/home/holetown/hercules_ws/UE_5.2/Engine/Binaries/Linux/UnrealEditor`
* **HERCULES Simulator Repo**: `/home/holetown/hercules_ws/HERCULES`
* **Project Research Repo**: `/home/holetown/resource_aware_exploration`
* **Active AirSim Settings**: `/home/holetown/Documents/AirSim/settings.json`

---

## 2. Multi-Robot Architecture (UAV + UGV Husky)

The simulation uses HERCULES `SimMode: "Hero"`, which runs concurrent UAV and UGV simulation in a single Unreal session.

### Robots Configured
1. **`Husky1` (Clearpath Husky UGV)**:
   * Vehicle Type: `CPHusky`
   * Spawn: `X: 0, Y: 0, Z: 0` (Floor level, no air drop)
   * Sensors: 16-channel 3D LiDAR, IMU, front-facing RGB camera (`front_center`)
   * Driving: Driven directly via `W/A/S/D` in the Unreal Engine viewport window (or via ROS 2 `/cmd_vel` when `husky_api_control:=true`).

2. **`Drone1` (Aerial Multirotor UAV)**:
   * Vehicle Type: `SimpleFlight`
   * Spawn: `X: 3, Y: 0, Z: -1.0, Yaw: 0` (Resting on floor beside Husky, facing forward)
   * Sensors: 16-channel 3D LiDAR, forward RGB camera (`0`), nadir/downward RGB camera (`3`, Pitch -90°)
   * Controls: ROS 2 services `/drone/takeoff`, `/drone/land`, `/drone/set_follow_husky`, and velocity topic `/drone/cmd_vel`.

### Live Simulation Ports
* Port `41452`: Husky UGV RPC server
* Port `41451`: Drone UAV RPC server

---

## 3. How to Run the Simulation

A turnkey launcher is located at `/home/holetown/resource_aware_exploration/run_uav_husky_simulation.sh`.

### Full Turnkey Launch (3 Terminal Tabs)
```bash
~/resource_aware_exploration/run_uav_husky_simulation.sh all
```
This opens:
* **Tab 1**: Unreal Engine 5.2 (`Blocks.uproject`)
* **Tab 2**: ROS 2 Multi-Robot Bridge & RViz2
* **Tab 3**: Interactive Teleop Console

### Modular Commands
```bash
~/resource_aware_exploration/run_uav_husky_simulation.sh clean    # Kills all simulation processes cleanly
~/resource_aware_exploration/run_uav_husky_simulation.sh restart  # Cleans and relaunches all 3 components
~/resource_aware_exploration/run_uav_husky_simulation.sh unreal   # Launch only Unreal Editor
~/resource_aware_exploration/run_uav_husky_simulation.sh ros      # Launch only ROS 2 Bridge + RViz2
~/resource_aware_exploration/run_uav_husky_simulation.sh teleop   # Launch only Teleop Console
```

### Operational Workflow Once Launched
1. **Unreal Editor**: When the editor window loads, click the green **Play (►)** button (or press `Alt + P`).
2. **Drive Husky**: Click inside the Unreal viewport (`Shift + F1` captures/releases mouse), then use **`W` / `A` / `S` / `D`** to drive.
3. **Control Drone**: In the teleoperation terminal tab:
   * Press **`t`**: Command Drone to take off to 8m altitude.
   * Press **`y`**: Toggle autonomous overhead tracking of the Husky.
   * Press **`g`**: Command Drone to land safely.
   * Press **`space`**: Emergency stop / hover in place.
4. **Camera Views**:
   * In Unreal viewport: In-game subwindows 0, 1, 2 show live cameras. Toggle visibility using number keys **`1`**, **`2`**, **`3`**.
   * In RViz2: Image display panels show live feeds for `/husky/camera/front/image_raw`, `/drone/camera/front/image_raw`, and `/drone/camera/downward/image_raw`.
5. **Real-Time Mapping**:
   * As the Husky drives, `octomap_server` ingests `/hercules/lidar/octomap_in` and updates the 2D occupancy grid `/map` live in RViz2.

---

## 4. Key Topics, Services, and Nodes

| Node | Type / Topic / Service | Description |
|---|---|---|
| `hercules_ros_bridge` | Node (`resource_aware_bringup`) | Bridges Unreal/AirSim RPC to ROS 2 topics & services |
| `octomap_server` | Node (`octomap_server`) | Converts 3D LiDAR point clouds to 2D occupancy grid `/map` |
| `rviz2_multi_robot` | Node (`rviz2`) | Pre-configured visualization GUI |
| `map_to_world_ned` | Static TF | Broadcasts static transform from `map` to `world_ned` |
| `/map` | `nav_msgs/msg/OccupancyGrid` | 2D dynamic occupancy map |
| `/hercules/lidar/octomap_in` | `sensor_msgs/msg/PointCloud2` | Filtered 3D point cloud feeding OctoMap |
| `/husky/camera/front/image_raw` | `sensor_msgs/msg/Image` | Husky front RGB camera |
| `/drone/camera/front/image_raw` | `sensor_msgs/msg/Image` | Drone forward RGB camera |
| `/drone/camera/downward/image_raw` | `sensor_msgs/msg/Image` | Drone nadir (top-down) camera |
| `/drone/takeoff` | `std_srvs/srv/Trigger` | Service to trigger takeoff |
| `/drone/land` | `std_srvs/srv/Trigger` | Service to trigger landing |
| `/drone/set_follow_husky` | `std_srvs/srv/SetBool` | Service to toggle autonomous tracking |

---

## 5. Knowledge Graph & Visualizers

### Codebase Knowledge Graph (Graphify)
The repository contains an AST and dependency knowledge graph mapping nodes, classes, and configurations.
* **To rebuild locally**:
  ```bash
  cd ~/resource_aware_exploration
  env -u PYTHONPATH /home/holetown/.local/share/graphify-venv/bin/python scripts/build_knowledge_graph.py
  ```
* **To view**:
  ```bash
  google-chrome ~/resource_aware_exploration/graphify-out/graph.html
  ```
  Or in VS Code: `Ctrl + Shift + P` -> `Graphify: Open Interactive Visualizer`.

### Live ROS 2 Computation Graph (`rqt_graph`)
To visualize active runtime nodes and topics while the simulation is running:
```bash
source /opt/ros/humble/setup.bash
rqt_graph
```

---

## 6. Critical Engineering Pitfalls & Rules

1. **AirSim NED Coordinate Frame**:
   * `-Z` is **UP**, `+Z` is **DOWN**.
   * Setting `"Z": -8.0` spawns the robot 8 meters in the air. Floor level is `"Z": 0` (Husky) and `"Z": -1.0` (Drone).
2. **SimpleFlight Yaw-Rate Stability**:
   * Never spam `moveByVelocityAsync(0, 0, 0, ...)` continuously at 20 Hz when the drone is idle. In SimpleFlight, re-initializing rate control every 50 ms resets the yaw integrator and causes the drone to spin continuously at `-4.0 rad/s`.
   * When manual inputs cease, call `hoverAsync()` once and allow the native autopilot to hold heading.
3. **No Teleporting During Takeoff**:
   * Do not call `simSetVehiclePose` while arming or taking off; it corrupts the gyro state estimator. Use `takeoffAsync().join()` followed by `moveToZAsync()`.
4. **Husky Input Routing**:
   * By default, `husky_api_control` is `false` so that driving with `W/A/S/D` in the Unreal Engine window works natively. If driving autonomously or via ROS 2 `/cmd_vel`, launch with `husky_api_control:=true`.
