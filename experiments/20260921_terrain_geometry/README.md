# Passive terrain geometry — 2026-09-21

Purpose: live simulator LiDAR -> elevation/slope/obstacle-height prototype and
RViz. Domain: synthetic (HERCULES CityMap session already running). No capture
trajectory or control action was started by this task. Geometry only; no ML.

Results: 10 tests pass; package build succeeds. Live mapper and RViz run with
nonempty, finite terrain fields. See `live_audit.json` (asynchronous output
samples), `rviz.png`, `build.txt`, `test_result.txt` and `mapper_fixed.log`.
`initial_decode_failure.log` preserves the failed first live attempt; structured
PointCloud2 decoding is fixed and regression-tested. Analytic and ROS-message
fixtures are software verification, never real terrain observations.

Detailed behavior, limitations, thresholds and commands:
`docs/guides/TERRAIN_GEOMETRY_RVIZ.md`.

Build/test reproduction:

```bash
source /opt/ros/humble/setup.bash
colcon --log-base ros2_ws/log build --base-paths ros2_ws/src --packages-select terrain_geometry \
  --build-base ros2_ws/build --install-base ros2_ws/install
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 colcon --log-base ros2_ws/log test --base-paths ros2_ws/src \
  --packages-select terrain_geometry --build-base ros2_ws/build --install-base ros2_ws/install
colcon test-result --test-result-base ros2_ws/build/terrain_geometry --verbose
```

Prototype config is tracked in the package. Git base/source hashes are in
`source_manifest.json`. No new dependencies installed. No Nav2/controller edits.
Mission planner/path length/mission time/area/energy: not applicable, passive
view only. CPU/GPU/RAM/temperature metrics: not collected. Detection accuracy
and true ground slope/height: not measured, no performance claim. Existing
Husky motion could be controlled by the operator or other processes; this
adapter only reads state and point returns.
