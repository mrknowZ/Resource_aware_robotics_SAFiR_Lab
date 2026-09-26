# 20260831T182123Z_j100_warehouse_p1b_r01 — Gazebo J100 warehouse, P1-B run 1

**Date:** 2026-08-31 · **Source:** simulation only — Gazebo Fortress, Clearpath J100 warehouse, ROS 2 Humble,
namespace `/j100_0000`. **Run status:** `aborted_for_safety`; P1-B did not pass (one 1.0 m `NavigateToPose` goal
succeeded, then the watchdog latched `COMMAND_STOP_TIMEOUT`). See
`results/20260831T182123Z_j100_warehouse_p1b_r01/README.md`.

## Files

| File | What it is |
|---|---|
| `20260831T182123Z_j100_warehouse_p1b_r01_0.db3` | the bag (SQLite, 545,804,288 bytes, Git LFS) |
| `metadata.yaml` | rosbag2 metadata |

## From `metadata.yaml`

- Storage `sqlite3`; **654,372 messages**; duration 1060.51 s; starting time 1,339,404,000,000 ns since epoch,
  i.e. about 1339 s — a simulation clock, not wall time.
- Topics with messages (count):

| Topic | Type | Messages |
|---|---|---|
| `/clock` | rosgraph_msgs/Clock | 353,501 |
| `/j100_0000/tf` | tf2_msgs/TFMessage | 122,858 |
| `/j100_0000/platform/odom/filtered` | nav_msgs/Odometry | 53,002 |
| `/j100_0000/platform/odom` | nav_msgs/Odometry | 50,485 |
| `/j100_0000/platform_velocity_controller/cmd_vel_out` | geometry_msgs/TwistStamped | 50,485 |
| `/j100_0000/sensors/lidar3d_0/scan` | sensor_msgs/LaserScan | 21,211 |
| `/j100_0000/local_costmap/costmap` | nav_msgs/OccupancyGrid | 1,325 |
| `/j100_0000/global_costmap/costmap` | nav_msgs/OccupancyGrid | 468 |
| `/j100_0000/navigate_to_pose/_action/feedback` | nav2_msgs/NavigateToPose_FeedbackMessage | 336 |
| `/map`, `/map_metadata` | nav_msgs | 213 each |
| `/j100_0000/cmd_vel`, `/j100_0000/platform/cmd_vel_unstamped` | geometry_msgs/Twist | 86 each |
| `/j100_0000/cmd_vel_nav` | geometry_msgs/Twist | 69 |
| `/j100_0000/first_motion_watchdog/event` | std_msgs/String | 8 |
| `/j100_0000/plan` | nav_msgs/Path | 4 |
| `/j100_0000/navigate_to_pose/_action/status`, `/j100_0000/tf_static`, lifecycle `transition_event` topics | — | 2 each |

Ten other recorded topics (the eight `first_motion/isolated/*` and `first_motion/disabled/*` command inputs,
`/j100_0000/platform/cmd_vel`, `navigate_through_poses` status) have 0 messages.

Experiment record (commands, validation, analysis script): `experiments/20260831T182123Z_j100_warehouse_p1b_r01/`.
