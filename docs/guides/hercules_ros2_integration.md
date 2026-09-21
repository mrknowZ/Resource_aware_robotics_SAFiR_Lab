# HERCULES Multi-Robot ROS 2 Integration Guide

> Scope update (2026-09-14): [../plans/RESEARCH_SCOPE.md](../plans/RESEARCH_SCOPE.md) governs the active paper/DINO workstream; [../status/CURRENT_STATUS.md](../status/CURRENT_STATUS.md) distinguishes current evidence from historical notes. Earlier phase restrictions and proposed architecture below are retained as historical context, not active scope.


This guide documents the ROS 2 integration connecting the **HERCULES** photorealistic multi-robot simulation (Unreal Engine 5.2.1 + Cosys-AirSim) with the **`resource_aware_exploration`** research stack.

---

## 1. System Architecture

```
+-----------------------------------------------------------------------------+
|                               UNREAL ENGINE 5                               |
|                         HERCULES SimMode: Hero                              |
|                                                                             |
|      +-------------------------+             +-------------------------+    |
|      |    Husky1 (CPHusky)     |             |   Drone1 (SimpleFlight) |    |
|      |   Ground Skid-Steer UGV |             |     Aerial Multirotor   |    |
|      +------------+------------+             +------------+------------+    |
|                   | RPC Port 41452                        | RPC Port 41451  |
+-------------------|---------------------------------------|-----------------+
                    |                                       |
+-------------------|---------------------------------------|-----------------+
|                   v                                       v                 |
|       hercules_husky_node                    hercules_drone_node            |
|       (airsim_ros_pkgs)                      (airsim_ros_pkgs)              |
|                                                                             |
|  Topics Published:                           Topics Published:              |
|   - .../Husky1/ground_truth/odom_local_ned    - .../Drone1/ground_truth/odom |
|   - .../Husky1/global_gps                     - .../Drone1/global_gps        |
|   - .../Husky1/imu                            - .../Drone1/0/Scene (RGB)     |
|   - .../Husky1/front_center/Scene (RGB)                                      |
|                                              Services:                      |
|  Topics Subscribed:                           - .../Drone1/takeoff           |
|   - .../Husky1/car_cmd (CarControls)          - .../Drone1/land              |
+-------------------+---------------------------------------+-----------------+
                    ^                                       ^
                    |                                       |
+-------------------|---------------------------------------|-----------------+
|   hercules_twist_to_car_cmd                      hercules_uav_controller    |
|   (resource_aware_bringup)                       (resource_aware_bringup)   |
|                                                                             |
|   Translates:                                    Features:                  |
|    /cmd_vel (geometry_msgs/Twist)                 - /drone/takeoff (Trigger)|
|    -> CarControls (throttle/steer/brake)          - /drone/land (Trigger)   |
|                                                   - /drone/set_follow_husky |
|   Enables standard Nav2 & teleop keyboard         - /drone/cmd_vel (Twist)  |
|   to steer Husky natively.                        - Auto-overhead tracking  |
+-----------------------------------------------------------------------------+
```

---

## 2. Why the UAV Appeared "Not Functioning"

In previous runs, two specific behaviors made the Drone appear unresponsive:
1. **AirSim Multirotor Arming Lifecycle**: SimpleFlight multirotors spawn on the ground in a disarmed `Landed` state (`landed_state = 1`). Unlike the Husky, they do not move or spin motors until an explicit API `armDisarm(True)` and `takeoffAsync()` command is executed.
2. **Viewport Keyboard Focus**: In `~/Documents/AirSim/settings.json`, `Husky1` has `"IsFpvVehicle": true`. In Unreal Engine PIE, keyboard strokes (arrows / WASD) are routed exclusively to the possessed FPV vehicle (`Husky1`). The drone ignores editor keystrokes when Husky has focus.
3. **API Control Lock**: When an external script enables API control, manual RC/Unreal inputs are disabled on that vehicle.

**Validation Result**: The drone flight dynamics, motor mixers, and collision boundaries were verified via direct API test. The UAV climbs cleanly to setpoint altitude, maintains tight position hold, and tracks the Husky with full physics stability.

---

## 3. How to Run the Integrated System

### Step 1: Start Unreal Engine Simulation
If the Unreal Editor is open:
1. Click the green **Play** button (or press `Alt + P`) in the Unreal toolbar.
2. The simulation will enter Play mode and start listening on ports `41451` (Drone) and `41452` (Husky).

*(If Unreal Editor needs to be launched from terminal)*:
```bash
/home/holetown/hercules_ws/UE_5.2/Engine/Binaries/Linux/UnrealEditor /home/holetown/hercules_ws/HERCULES/Unreal/Environments/Blocks/Blocks.uproject
```

### Step 2: Launch the HERCULES ROS 2 Multi-Robot Stack
In a new terminal:
```bash
source /opt/ros/humble/setup.bash
source /home/holetown/hercules_ws/HERCULES/ros2/install/setup.bash
source /home/holetown/resource_aware_exploration/ros2_ws/install/setup.bash

ros2 launch resource_aware_bringup hercules_multi_robot.launch.py
```
This automatically launches:
- `hercules_husky_node` on port 41452
- `hercules_drone_node` on port 41451
- `hercules_twist_to_car_cmd` bridge (`/cmd_vel` -> `/hercules_husky_node/Husky1/car_cmd`)
- `hercules_uav_controller` (takeoff/landing services and autonomous overhead tracking)
- Static TF transforms (`map` -> `world_ned`)

### Step 3: Launch Multi-Robot Teleoperation Console
In another terminal:
```bash
source /opt/ros/humble/setup.bash
source /home/holetown/resource_aware_exploration/ros2_ws/install/setup.bash

python3 /home/holetown/resource_aware_exploration/scripts/hercules_teleop.py
```

**Controls**:
- `t` : Command Drone to Takeoff and climb to 8m altitude
- `l` : Command Drone to Land safely
- `f` : Toggle Autonomous Overhead Tracking of Husky (True/False)
- `w` / `s` : Drive Husky Forward / Reverse
- `a` / `d` : Steer Husky Left / Right
- `Space` : Emergency Brake
- `u` / `o` : Drone Ascend / Descend
- `i` / `k` : Drone Fly Forward / Backward
- `j` / `;` : Drone Rotate Left / Right
- `1` - `5` : Adjust Husky Speed (0.5 to 2.5 m/s)

---

## 4. Visualizing in RViz2
To visualize both robots, their odometry, and cameras:
```bash
source /opt/ros/humble/setup.bash
source /home/holetown/hercules_ws/HERCULES/ros2/install/setup.bash
source /home/holetown/resource_aware_exploration/ros2_ws/install/setup.bash

rviz2 -d $(ros2 pkg prefix resource_aware_bringup)/share/resource_aware_bringup/rviz/hercules_multi_robot.rviz
```

---

## 5. Key ROS 2 Topics and Services

| Entity | Topic / Service | Type | Purpose |
|---|---|---|---|
| Husky UGV | `/cmd_vel` | `geometry_msgs/msg/Twist` | Standard velocity commands (Nav2 / Teleop) |
| Husky UGV | `/hercules_husky_node/Husky1/car_cmd` | `airsim_interfaces/msg/CarControls` | Direct simulator wheel/steering controls |
| Husky UGV | `/hercules_husky_node/Husky1/ground_truth/odom_local_ned` | `nav_msgs/msg/Odometry` | Ground-truth UGV odometry |
| Husky UGV | `/hercules_husky_node/Husky1/global_gps` | `sensor_msgs/msg/NavSatFix` | UGV GNSS fix |
| Husky UGV | `/hercules_husky_node/Husky1/imu` | `sensor_msgs/msg/Imu` | UGV IMU feed |
| Husky UGV | `/hercules_husky_node/Husky1/front_center/Scene` | `sensor_msgs/msg/Image` | UGV front camera RGB |
| Drone UAV | `/drone/takeoff` | `std_srvs/srv/Trigger` | Command autonomous UAV takeoff |
| Drone UAV | `/drone/land` | `std_srvs/srv/Trigger` | Command autonomous UAV landing |
| Drone UAV | `/drone/set_follow_husky` | `std_srvs/srv/SetBool` | Toggle overhead tracking of Husky |
| Drone UAV | `/drone/cmd_vel` | `geometry_msgs/msg/Twist` | Manual 3D flight velocity control |
| Drone UAV | `/drone/status` | `std_msgs/msg/String` | UAV flight mode & altitude telemetry |
| Drone UAV | `/hercules_drone_node/Drone1/ground_truth/odom_local_ned` | `nav_msgs/msg/Odometry` | UAV odometry |
| Drone UAV | `/hercules_drone_node/Drone1/0/Scene` | `sensor_msgs/msg/Image` | Aerial imagery for resource-aware priors |
