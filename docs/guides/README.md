# docs/guides/ — how-to guides and setup notes

How-to material. The **current** everyday guide is [`../USER_GUIDE.md`](../USER_GUIDE.md) (the `rae`
command). Most files here date from 2026-09-11 to 09-22, describe the older ROS-bridge / UE 5.2 setup, and
may contain stale paths (UE 5.2 and `~/hercules_ws/HERCULES` were removed on 2026-10-13; use
`~/hercules_ws/UE_5.4` and `~/hercules_ws/HERCULES54`); several start with a 2026-09-14 "scope update" banner.

| File | What it covers | Status |
|---|---|---|
| `JACKAL_OUTDOOR_CAPTURE.md` | Passive outdoor recording with the real Jackal and DJI Mini 5 Pro (`scripts/field/`) | current for field work (needs separate approval) |
| `TERRAIN_GEOMETRY_RVIZ.md` | Viewing the passive `terrain_geometry` LiDAR mapper in RViz | current for that package (dormant) |
| `DATA_MANAGEMENT.md` | Data handling rules (mentions `ml/energy/`, which does not exist — audit §9) | partly stale; output folders are in [`../CODEBASE_MAP.md`](../CODEBASE_MAP.md) |
| `GITHUB_UPLOAD.md` | The 2026-09-11 GitHub snapshot upload | historical |
| `AI_HERCULES_SETUP_GUIDE.md` | AI briefing on the HERCULES multi-robot simulation and ROS 2 architecture | historical (ROS-bridge path) |
| `unreal_engine_hercules_guide.md` | Beginner's guide to UE 5 and Cesium for HERCULES | historical (UE 5.2 era); still useful for editor basics |
| `hercules_ros2_integration.md` | ROS 2 integration of HERCULES (`resource_aware_bringup` bridge) | historical (the pipeline no longer uses ROS) |
| `hercules_investigation_part1.md`, `hercules_investigation_part2.md` | HERCULES investigation: findings; risks, comparison, decision, roadmap | historical (led to D-012) |
| `HERCULES_FOREST_SETUP.md` | Installing the photorealistic forest environment in UE 5.2.1 | historical (forest env abandoned) |

## Current documents instead

[`../USER_GUIDE.md`](../USER_GUIDE.md) · [`../CODEBASE_MAP.md`](../CODEBASE_MAP.md) · [`simulation/README.md`](../../simulation/README.md)
(simulator checkouts and settings) · [`../knowledge_base/`](../knowledge_base/README.md) · [`../README.md`](../README.md)
