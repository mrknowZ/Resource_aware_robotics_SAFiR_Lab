# ros2_ws/src/terrain_geometry/terrain_geometry

Source files in this folder. See the [complete source index](../../../../docs/audit/SOURCE_INDEX.md) for symbols and imports.

| File | Purpose |
|---|---|
| [__init__.py](__init__.py) | See source and parent package README. |
| [core.py](core.py) | ROS-independent, conservative 2.5D surface estimates from gravity-aligned XYZ. |
| [hercules_readonly.py](hercules_readonly.py) | Read-only adapter for this HERCULES fork's sensor-local LiDAR returns. |
| [node.py](node.py) | Passive PointCloud2 -> geometric layers. Never publishes control commands. |
| [visualization.py](visualization.py) | Display-only mesh over observed cells; does not modify costs or fill holes. |

Keep package-relative paths stable. Do not run robot-motion tools without human authorization.
