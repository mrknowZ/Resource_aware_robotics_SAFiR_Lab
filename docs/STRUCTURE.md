# Repository structure

Use `rae` for everyday work. Run `rae structure` to browse source by folder or
`rae structure --write` to refresh [the complete source index](audit/SOURCE_INDEX.md).
The index reads all 318 current source paths in its stated scope, including Python
symbols/imports. It is structural coverage, not a correctness review of every line.

| Folder | Contents and subfolders |
|---|---|
| `tools/` | User-facing `rae` command |
| `scripts/monitoring/` | Compute-resource CSV logger |
| `scripts/media/` | Screen capture and presentation recording |
| `scripts/maintenance/` | Repository source inventory |
| `scripts/field/` | Jackal recording, camera/IMU/LiDAR processing, labels and evaluation; `tests/` for fixtures |
| `scripts/aerial_demo/`, `scripts/dinov3_demo/` | Existing feature demos; also imported by other code |
| `scripts/tests/`, `scripts/fixtures/` | Tests and explicitly labelled fixture inputs |
| `scripts/` remaining entry points | Simulation capture, planning, datasets and evaluations; see source index for each file |
| `ml/exploration/` | World, visibility, frontier detection, planning (predicted outputs along a path), B1/B3/B4 selection, LiDAR map while driving, online correction, RViz input sheet, tests |
| `ml/energy/`, `ml/trajectory/` | Battery/drive models and geometric outcome prediction |
| `ml/aerial_features/`, `ml/terrain_costs/`, `ml/data_readiness/` | Patch preparation, label math, data checks |
| `ml/traversability/`, `ml/dinov2/`, `ml/dinov3/` | Model implementations and tests |
| `ml/costmap/` | Cost-map geometry and planning |
| `ros2_ws/src/terrain_geometry/` | ROS terrain geometry package, launch/config/RViz/tests |
| `ros2_ws/src/resource_aware_bringup/` | ROS bridges, launch/config, watchdog, behaviour trees, tests |
| `simulation/hercules/` | Existing simulator assets and editor tools; simulator executables live outside this repo |
| `config/`, `setup/` | Configuration and environment setup |
| `docs/` | Plans, field protocols, references, status, audits, knowledge base, reports and handoffs |
| `experiments/`, `rosbags/` | Captures/session logs and original ROS recordings |
| `datasets/`, `models/`, `results/` | Prepared data, weights, evaluations/reports respectively |
| `graphify-out/` | Generated source-navigation graph |
| `archive/`, `_QUARANTINE_FABRICATED_DATA_20260917/` | Historical and invalid evidence, preserved |
| `log/`, `ros2_ws/build/`, `ros2_ws/install/` | Runtime/build artifacts; preserved |

## Compatibility and preservation

`resource_logger.py` and `record_screen.py` moved byte-for-byte into their new
subfolders. Their old `scripts/` paths are relative symlinks, so callers and historical
commands still resolve. No file or data was deleted. Other scripts stay at their
established paths: many derive repository roots from `__file__` or import sibling
modules. Dataset manifests can contain absolute paths. Moving these indiscriminately
would break reproducibility. Their folder/file navigation is now complete in the index.

Existing captures, model weights, failed runs, archives and quarantine were not moved.
No placeholder ROS packages were created. New work should use the named folders above;
any later bulk migration needs dependency-aware compatibility and validation.
