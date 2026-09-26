# 20260902T185229Z_j100_warehouse_p1b_r02_recorder_option_preflight — first r02 recorder (stationary)

**Date:** 2026-09-02 · **Source:** simulation only — Gazebo Fortress, Clearpath J100 warehouse, namespace
`/j100_0000`. **Status:** preserved partial recording, stationary only.

## Why it exists (from `experiments/20260902T185229Z_j100_warehouse_p1b_r02/manifest.yaml`)

"The initial recorder was stopped before goal selection because it omitted `--include-unpublished-topics`. That
stationary-only segment is preserved separately with suffix `_recorder_option_preflight`; the primary r02
recorder started before successful live goal selection and subscribed to every requested topic." The DB3 inside
carries the same file name as the main r02 bag (`20260902T185229Z_j100_warehouse_p1b_r02_0.db3`) but is a
different, smaller file.

## Files

| File | What it is |
|---|---|
| `20260902T185229Z_j100_warehouse_p1b_r02_0.db3` | the bag (SQLite, 24,862,720 bytes, Git LFS) |
| `metadata.yaml` | rosbag2 metadata |

## From `metadata.yaml`

**26,866 messages**, duration 43.54 s, storage `sqlite3`. Topics with messages: `/clock` 14,504;
`/j100_0000/tf` 5,045; `/j100_0000/platform/odom/filtered` 2,177; `/j100_0000/platform/odom` 2,074;
`/j100_0000/platform_velocity_controller/cmd_vel_out` 2,074; `/j100_0000/sensors/lidar3d_0/scan` 870;
`/j100_0000/local_costmap/costmap` 74; `/j100_0000/global_costmap/costmap` 25; `/map` 10; `/map_metadata` 10;
`/j100_0000/tf_static` 2; `/j100_0000/first_motion_watchdog/event` 1. All command, plan, action and lifecycle
topics: 0 messages.
