# 20260902T185229Z_j100_warehouse_p1b_r02 — Gazebo J100 warehouse, P1-B run 2 (no metadata.yaml)

**Date:** 2026-09-02 · **Source:** simulation only — Gazebo Fortress, Clearpath J100 warehouse, ROS 2 Humble,
namespace `/j100_0000`. **Run status:** the experiment record
(`experiments/20260902T185229Z_j100_warehouse_p1b_r02/manifest.yaml`) says `status: awaiting_exact_user_approval`,
`classification: pending`: the run was prepared up to goal approval, and no later outcome is recorded there.
No analysis of this bag exists in `results/`.

## Files

| File | What it is |
|---|---|
| `20260902T185229Z_j100_warehouse_p1b_r02_0.db3` | the bag (SQLite, 911,433,728 bytes, Git LFS) |

**`metadata.yaml` is missing**, so `ros2 bag info` will not work on this folder. The recorder console log
(`experiments/20260902T185229Z_j100_warehouse_p1b_r02/bag_console.log`) ends right after "All requested topics
are subscribed", with no shutdown message. rosbag2 writes `metadata.yaml` when the recorder stops, so the
recorder was probably never stopped cleanly (unverified). `ros2 bag reindex` could rebuild the file; it was not
run.

## Contents counted directly from the DB3 (read-only SQLite query, 2026-09-25)

- **995,602 messages**; storage timestamps span 1,788,375,754.02 s to 1,788,377,381.02 s since epoch
  (≈ 1627 s, about 27 min).
- Topics with messages: `/clock` 537,360; `/j100_0000/tf` 187,558; `/j100_0000/platform/odom/filtered` 80,589;
  `/j100_0000/platform/odom` 76,755; `/j100_0000/platform_velocity_controller/cmd_vel_out` 76,755;
  `/j100_0000/sensors/lidar3d_0/scan` 32,242; `/j100_0000/local_costmap/costmap` 2,688;
  `/j100_0000/global_costmap/costmap` 933; `/map` 326; `/map_metadata` 326;
  `/j100_0000/first_motion/isolated/gazebo_teleop_cmd_vel` 44; `/j100_0000/first_motion_watchdog/event` 7;
  `/j100_0000/cmd_vel_nav` 1; nine lifecycle `transition_event` topics 2 each.
- `navigate_to_pose/_action/status` and `_action/feedback` have **0 messages**: no navigation goal is recorded in
  this bag. `/j100_0000/tf_static` also has 0 (no static transforms recorded).

The stationary segment recorded by the first recorder (stopped for a missing option) is in
`../20260902T185229Z_j100_warehouse_p1b_r02_recorder_option_preflight/`.
