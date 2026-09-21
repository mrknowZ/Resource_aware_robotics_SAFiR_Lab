# UAV-Assisted Terrain Awareness with DINO Features

Research implementation for Clearpath Jackal field data and HERCULES UAV–UGV simulation. The immediate goal is a reproduction of the [UAV-assisted terrain-awareness paper](https://arxiv.org/html/2409.18253v2), followed by a DINOv2/DINOv3 feature comparison against its ResNet18 baseline. Resource-aware exploration remains the longer-term objective.

**Current state:** data/integration groundwork, with label utilities, an offline patch pipeline, and a fixture-tested ResNet18 baseline implemented. No trained DINO predictor, complete paired aerial dataset, or validated autonomous field system is claimed. Original Phase 1 has not passed.

## Start here

- [Active requirements and scope](docs/plans/RESEARCH_SCOPE.md)
- [Current evidence and blockers](docs/status/CURRENT_STATUS.md)
- [Implementation plan](docs/plans/PROJECT_PLAN.md) and [milestones](docs/plans/PHASES.md)
- [Architecture](docs/reference/ARCHITECTURE.md) and [repository map](docs/reference/REPOSITORY_MAP.md)
- [Experiments](docs/status/EXPERIMENT_PROTOCOL.md) and [data management](docs/guides/DATA_MANAGEMENT.md)
- [Paper method and adaptation notes](docs/plans/reimpl_uav_terrain_awareness_PLAN.md)
- [HERCULES capture pilot](docs/plans/HERCULES_PILOT_PLAN.md)
- [Jackal + Mini 5 Pro outdoor recording](docs/guides/JACKAL_OUTDOOR_CAPTURE.md) — passive preflight, required sensor streams and post-recording audit
- [Graphify code navigation](docs/reference/CODEBASE_KNOWLEDGE.md)

## Data flow

Aerial images + robot pose/IMU → aligned patches and terrain labels → ResNet18 / DINOv2 / DINOv3 regressors → terrain-cost map → offline route evaluation → approved robot validation.

## Computer roles and checkout

Desktop: simulation and ML. Field laptop: RViz and recordings. Jackal onboard: robot drivers and sensor publishing. ROS target is Ubuntu 22.04, ROS 2 Humble, Python 3.10; inspect each machine before installing dependencies.

With Git and Git LFS installed, clone code without historical recording downloads:

```bash
GIT_LFS_SKIP_SMUDGE=1 git clone https://github.com/mrknowZ/Resource_aware_robotics_SAFiR_Lab.git
cd Resource_aware_robotics_SAFiR_Lab
```

On the desktop, run `git lfs pull` when the historical recordings are needed. Build only required ROS packages in a compatible clean environment; cloning is not hardware setup. Existing simulation launch files are not field launch instructions.

## Implemented and planned folders

`ros2_ws/src/resource_aware_bringup/` contains existing ROS integration. `ml/terrain_costs/` contains label utilities. `ml/aerial_features/` implements offline patch generation and `ml/traversability/` implements the ResNet18/constant baseline; these have fixture tests, not research dataset results. `ml/dinov2/` remains planned. See [M1–M3 evidence](docs/status/M1_M3_EXECUTION.md). `simulation/hercules/`, `experiments/`, `results/` and `rosbags/` retain their existing paths.

## Safety and reproducibility

Read [AGENTS.md](AGENTS.md). Never automatically command physical motion or change motor safety settings. HERCULES is the future simulator; Gazebo evidence is frozen. Record datasets, splits, model versions, commands, commits and failures. Keep synthetic and real data separate. See [historical documentation](docs/archive/pre_dino_alignment_20260914/README.md) for the former broader roadmap.
