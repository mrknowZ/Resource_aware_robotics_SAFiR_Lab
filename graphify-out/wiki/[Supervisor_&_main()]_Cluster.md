# [Supervisor & main()] Cluster

> 25 nodes · cohesion 0.14

## Key Concepts

- [Supervisor](file:///home/holetown/resource_aware_exploration/experiments/20260831T182123Z_j100_warehouse_p1b_r01/one_goal_supervisor.py#L68) (18 connections)
- [main()](file:///home/holetown/resource_aware_exploration/experiments/20260831T182123Z_j100_warehouse_p1b_r01/one_goal_supervisor.py#L347) (13 connections)
- **Node** (6 connections)
- [._latch_abort()](file:///home/holetown/resource_aware_exploration/experiments/20260831T182123Z_j100_warehouse_p1b_r01/one_goal_supervisor.py#L272) (6 connections)
- [one_goal_supervisor.py](file:///home/holetown/resource_aware_exploration/experiments/20260831T182123Z_j100_warehouse_p1b_r01/one_goal_supervisor.py#L1) (4 connections)
- [one_goal_supervisor.py](file:///home/holetown/resource_aware_exploration/experiments/20260902T185229Z_j100_warehouse_p1b_r02/one_goal_supervisor.py#L1) (4 connections)
- [._record_twist()](file:///home/holetown/resource_aware_exploration/experiments/20260831T182123Z_j100_warehouse_p1b_r01/one_goal_supervisor.py#L210) (4 connections)
- [spin_until()](file:///home/holetown/resource_aware_exploration/experiments/20260831T182123Z_j100_warehouse_p1b_r01/one_goal_supervisor.py#L341) (3 connections)
- [.check_motion_health()](file:///home/holetown/resource_aware_exploration/experiments/20260831T182123Z_j100_warehouse_p1b_r01/one_goal_supervisor.py#L292) (3 connections)
- [.current_pose()](file:///home/holetown/resource_aware_exploration/experiments/20260831T182123Z_j100_warehouse_p1b_r01/one_goal_supervisor.py#L278) (3 connections)
- [.__init__()](file:///home/holetown/resource_aware_exploration/experiments/20260831T182123Z_j100_warehouse_p1b_r01/one_goal_supervisor.py#L69) (3 connections)
- [._on_twist()](file:///home/holetown/resource_aware_exploration/experiments/20260831T182123Z_j100_warehouse_p1b_r01/one_goal_supervisor.py#L230) (3 connections)
- [yaw_from_quaternion()](file:///home/holetown/resource_aware_exploration/experiments/20260831T182123Z_j100_warehouse_p1b_r01/one_goal_supervisor.py#L61) (3 connections)
- [generate_launch_description()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/launch/j100_first_motion_watchdog.launch.py#L8) (2 connections)
- [generate_launch_description()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/launch/j100_phase1_rviz.launch.py#L8) (2 connections)
- [._freshness_callback()](file:///home/holetown/resource_aware_exploration/experiments/20260831T182123Z_j100_warehouse_p1b_r01/one_goal_supervisor.py#L174) (2 connections)
- [._on_controller_output()](file:///home/holetown/resource_aware_exploration/experiments/20260831T182123Z_j100_warehouse_p1b_r01/one_goal_supervisor.py#L239) (2 connections)
- [._on_filtered_odom()](file:///home/holetown/resource_aware_exploration/experiments/20260831T182123Z_j100_warehouse_p1b_r01/one_goal_supervisor.py#L189) (2 connections)
- [._on_watchdog_event()](file:///home/holetown/resource_aware_exploration/experiments/20260831T182123Z_j100_warehouse_p1b_r01/one_goal_supervisor.py#L250) (2 connections)
- [.request_cancel_if_needed()](file:///home/holetown/resource_aware_exploration/experiments/20260831T182123Z_j100_warehouse_p1b_r01/one_goal_supervisor.py#L334) (2 connections)
- [j100_first_motion_watchdog.launch.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/launch/j100_first_motion_watchdog.launch.py#L1) (1 connections)
- [j100_phase1_rviz.launch.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/launch/j100_phase1_rviz.launch.py#L1) (1 connections)
- [._on_feedback()](file:///home/holetown/resource_aware_exploration/experiments/20260831T182123Z_j100_warehouse_p1b_r01/one_goal_supervisor.py#L264) (1 connections)
- [._on_map()](file:///home/holetown/resource_aware_exploration/experiments/20260831T182123Z_j100_warehouse_p1b_r01/one_goal_supervisor.py#L180) (1 connections)
- [._on_plan()](file:///home/holetown/resource_aware_exploration/experiments/20260831T182123Z_j100_warehouse_p1b_r01/one_goal_supervisor.py#L242) (1 connections)

## Class Diagram

```mermaid
classDiagram
    class Supervisor {
        +one_goal_supervisor.py()
        +.__init__()
        +._freshness_callback()
        +._on_map()
        +._on_filtered_odom()
        +._record_twist()
        +._on_twist()
        +._on_controller_output()
        +._on_plan()
        +._on_watchdog_event()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/experiments/20260831T182123Z_j100_warehouse_p1b_r01/one_goal_supervisor.py](file:///home/holetown/resource_aware_exploration/experiments/20260831T182123Z_j100_warehouse_p1b_r01/one_goal_supervisor.py)
- [/home/holetown/resource_aware_exploration/experiments/20260902T185229Z_j100_warehouse_p1b_r02/one_goal_supervisor.py](file:///home/holetown/resource_aware_exploration/experiments/20260902T185229Z_j100_warehouse_p1b_r02/one_goal_supervisor.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/launch/j100_first_motion_watchdog.launch.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/launch/j100_first_motion_watchdog.launch.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/launch/j100_phase1_rviz.launch.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/launch/j100_phase1_rviz.launch.py)

## Audit Trail

- EXTRACTED: 83 (90%)
- INFERRED: 9 (10%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*