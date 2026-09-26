# terrain_geometry — passive LiDAR terrain-geometry mapper

An `ament_python` package that turns a gravity-aligned LiDAR point cloud into a 2.5D grid of elevation,
slope, obstacle height and height steps, and shows it in RViz. It is **passive**: it never publishes
control commands, and a missing LiDAR return is treated as unknown, never as free space. It is not a
volumetric occupancy map, a terrain classifier or an approved navigation layer.

Status: **dormant** (2026-09-22). Not part of the current capture/evaluation pipeline. Whether anyone still
uses it is unverified (audit §10).

## Contents

| Path | What it is |
|---|---|
| `terrain_geometry/core.py` | ROS-independent maths: conservative 2.5D surface estimates (local plane fits need two-dimensional support; steps and height spread kept separate) |
| `terrain_geometry/node.py` | Node `terrain_mapper`: PointCloud2 (+ TF) → `/terrain/costmap` (OccupancyGrid), `/terrain/surface` and `/terrain/obstacles` (PointCloud2), `/terrain/surface_mesh` (Marker), `/terrain/status` (String) |
| `terrain_geometry/visualization.py` | Display-only surface mesh over observed cells (does not change costs or fill holes) |
| `terrain_geometry/hercules_readonly.py` | Console script `hercules_lidar_readonly`: reads HERCULES LiDAR returns and vehicle pose over RPC (`getLidarData`, `simGetVehiclePose` only; no control, arming or reset) and publishes them as PointCloud2 on `/terrain/input_points` |
| `config/terrain.yaml` | Mapper parameters (input topic `/terrain/input_points`, 0.4 m cells, 24 m width, slope limit 20°, obstacle 0.25 m, step 0.20 m, 2 Hz) |
| `launch/terrain.launch.py` | Mapper + RViz. Arguments: `config`, `rviz` (true), `simulator` (false; true also starts the read-only HERCULES adapter), `sim_python` (default `~/hercules_ws/herculesvenv/bin/python`) |
| `rviz/terrain.rviz` | RViz profile |
| `test/` | `test_core.py`, `test_geometry.py`, `test_ros_messages.py`, `test_visualization.py` |
| `setup.py`, `setup.cfg`, `package.xml`, `resource/` | Package metadata; console scripts `terrain_mapper`, `hercules_lidar_readonly` |

## How to build, run and test

```bash
cd /home/holetown/resource_aware_exploration/ros2_ws
source /opt/ros/humble/setup.bash
colcon build --packages-select terrain_geometry
source install/setup.bash
ros2 launch terrain_geometry terrain.launch.py simulator:=true      # with HERCULES already running
```

Tests: 19 passed in the audit with `ros2_ws/install` sourced; without it, collection errors.

**Caution:** the HERCULES LiDAR sensor segfaults on foliage-dense scenes
([`simulation/hercules/patches/README.md`](../../../simulation/hercules/patches/README.md)). Reading LiDAR with
`simulator:=true` on such a map may crash the simulator (unverified for this adapter). Do not run it next to
a capture: only one client should drive or load the simulator at a time.

## Inputs and outputs

- Input: a PointCloud2 on `input_topic` (or the HERCULES adapter), TF from `fixed_frame` to `tracking_frame`.
- Output: ROS topics only (grids, markers, status); nothing written to disk.

## Related

[`docs/guides/TERRAIN_GEOMETRY_RVIZ.md`](../../../docs/guides/TERRAIN_GEOMETRY_RVIZ.md) (how to view it) ·
[`../../README.md`](../../README.md)
