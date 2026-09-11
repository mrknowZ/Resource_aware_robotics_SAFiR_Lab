# Community 6

> 40 nodes · cohesion 0.08

## Key Concepts

- **str** (14 connections)
- [HerculesROSBridge](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_ros_bridge.py#L43) (12 connections)
- [HerculesUAVController](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_uav_controller.py#L26) (10 connections)
- [main()](file:///home/holetown/resource_aware_exploration/experiments/20260831T182123Z_j100_warehouse_p1b_r01/analyze_p1b_bag.py#L77) (7 connections)
- [main()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_validate_j100.py#L58) (7 connections)
- [unreal_validate_j100.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_validate_j100.py#L1) (6 connections)
- [analyze_p1b_bag.py](file:///home/holetown/resource_aware_exploration/experiments/20260831T182123Z_j100_warehouse_p1b_r01/analyze_p1b_bag.py#L1) (5 connections)
- [analyze_p1b_bag.py](file:///home/holetown/resource_aware_exploration/experiments/20260902T185229Z_j100_warehouse_p1b_r02/analyze_p1b_bag.py#L1) (5 connections)
- [.connect_sim()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_uav_controller.py#L90) (4 connections)
- [acceleration_metrics()](file:///home/holetown/resource_aware_exploration/experiments/20260831T182123Z_j100_warehouse_p1b_r01/analyze_p1b_bag.py#L40) (3 connections)
- [odometry_stop_metrics()](file:///home/holetown/resource_aware_exploration/experiments/20260831T182123Z_j100_warehouse_p1b_r01/analyze_p1b_bag.py#L57) (3 connections)
- [stamp_seconds()](file:///home/holetown/resource_aware_exploration/experiments/20260831T182123Z_j100_warehouse_p1b_r01/analyze_p1b_bag.py#L29) (3 connections)
- [yaw_from_quaternion()](file:///home/holetown/resource_aware_exploration/experiments/20260831T182123Z_j100_warehouse_p1b_r01/analyze_p1b_bag.py#L33) (3 connections)
- [main()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_ros_bridge.py#L502) (3 connections)
- [.takeoff_callback()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_uav_controller.py#L100) (3 connections)
- [main()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_uav_controller.py#L215) (3 connections)
- [hercules_ros_bridge.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_ros_bridge.py#L1) (3 connections)
- [close()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_validate_j100.py#L38) (3 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/build_knowledge_graph.py#L10) (2 connections)
- [.land_cb()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_ros_bridge.py#L184) (2 connections)
- [.sensor_loop()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_ros_bridge.py#L368) (2 connections)
- [.takeoff_cb()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_ros_bridge.py#L164) (2 connections)
- [quat_to_rot_matrix()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_ros_bridge.py#L34) (2 connections)
- [.control_loop()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_uav_controller.py#L158) (2 connections)
- [.__init__()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_uav_controller.py#L27) (2 connections)
- *... and 15 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class HerculesROSBridge {
        +hercules_ros_bridge.py()
        +.__init__()
        +.check_connection()
        +.cmd_vel_cb()
        +.drone_vel_cb()
        +.takeoff_cb()
        +.land_cb()
        +.follow_cb()
        +.telemetry_loop()
        +.sensor_loop()
    }
    class HerculesUAVController {
        +hercules_uav_controller.py()
        +.__init__()
        +.connect_sim()
        +.takeoff_callback()
        +.land_callback()
        +.set_follow_callback()
        +.cmd_vel_callback()
        +.control_loop()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/experiments/20260831T182123Z_j100_warehouse_p1b_r01/analyze_p1b_bag.py](file:///home/holetown/resource_aware_exploration/experiments/20260831T182123Z_j100_warehouse_p1b_r01/analyze_p1b_bag.py)
- [/home/holetown/resource_aware_exploration/experiments/20260902T185229Z_j100_warehouse_p1b_r02/analyze_p1b_bag.py](file:///home/holetown/resource_aware_exploration/experiments/20260902T185229Z_j100_warehouse_p1b_r02/analyze_p1b_bag.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_ros_bridge.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_ros_bridge.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_uav_controller.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_uav_controller.py)
- [/home/holetown/resource_aware_exploration/scripts/build_knowledge_graph.py](file:///home/holetown/resource_aware_exploration/scripts/build_knowledge_graph.py)
- [/home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_validate_j100.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_validate_j100.py)

## Audit Trail

- EXTRACTED: 110 (84%)
- INFERRED: 21 (16%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*