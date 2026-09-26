# ros2_ws/ — ROS 2 Humble workspace

The project's ROS 2 packages. **The current research pipeline does not use ROS**: captures talk to the
HERCULES simulator directly over the AirSim RPC ports (see [`scripts/README.md`](../scripts/README.md)).
These packages hold the earlier ROS-bridge path for HERCULES, the frozen Gazebo/Nav2 Phase-1 evidence for
the Jackal J100, and a passive LiDAR terrain-geometry mapper. Whether anyone still uses the ROS-bridge
path or `terrain_geometry` is unverified (audit §10).

## Contents

| Path | What it is | Status | Tests |
|---|---|---|---|
| [`src/resource_aware_bringup/`](src/resource_aware_bringup/README.md) | ament_cmake package: (a) HERCULES ROS bridge nodes and launch file; (b) J100 Phase-1 Nav2 configuration, motion watchdog, RViz profile, map-freshness probe | (a) not used by the current pipeline; (b) frozen evidence (decision D-012) | 73 pass (audit, ROS sourced) |
| [`src/terrain_geometry/`](src/terrain_geometry/README.md) | ament_python package: passive PointCloud2 → elevation, slope and obstacle layers; read-only HERCULES LiDAR adapter | dormant | 19 pass with `ros2_ws/install` sourced (audit) |
| `build/`, `install/`, `log/` | colcon build output | generated, git-ignored | — |

## How to build and test

Always run colcon **from `ros2_ws/`** (running it from the repository root is how the stray `log/` folder at
the root was created — audit A11):

```bash
cd /home/holetown/resource_aware_exploration/ros2_ws
source /opt/ros/humble/setup.bash
colcon build
colcon test && colcon test-result --verbose
source install/setup.bash
```

The audit ran the Python tests with ROS sourced (73 passed for `resource_aware_bringup`) and with
`ros2_ws/install` sourced (19 passed for `terrain_geometry`; collection errors without it). Use
`PYTEST_DISABLE_PLUGIN_AUTOLOAD=1` when calling pytest directly (`docs/knowledge_base/tooling.md`).

## Safety

`AGENTS.md` forbids automatically sending motion to a physical robot. In this workspace:
- The HERCULES bridge forwards `/cmd_vel` and `/drone/cmd_vel` to the **simulated** Husky and drone when
  launched with `husky_api_control:=true`. Anything publishing `/cmd_vel` on the same ROS domain would then
  drive the simulated Husky, and a physical robot on the same domain could also receive it.
- The J100 Nav2 launches start Nav2 for a namespaced J100 (`j100_0000` by default, the simulation robot).
  Do not launch them against the real Jackal (`/j100_0751`) without explicit human approval.
- `terrain_geometry` and `j100_map_freshness_probe` are passive (no control publishers).

## Related

- [`docs/guides/hercules_ros2_integration.md`](../docs/guides/hercules_ros2_integration.md) — the ROS-bridge path (historical).
- [`docs/guides/TERRAIN_GEOMETRY_RVIZ.md`](../docs/guides/TERRAIN_GEOMETRY_RVIZ.md) — the terrain mapper in RViz.
- [`docs/status/DECISIONS.md`](../docs/status/DECISIONS.md) — D-012 (HERCULES only; Gazebo frozen).
- [`docs/diagrams/`](../docs/diagrams/README.md) — ROS runtime and Nav2 diagrams (historical, 02–06 and 08).
