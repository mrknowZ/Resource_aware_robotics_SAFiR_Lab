# Resource-Aware Off-Road Exploration

## Research Objective

Develop a modular resource-aware autonomous off-road exploration framework for Clearpath Jackal and Husky UGVs that maximizes useful area coverage while accounting for travel distance, terrain risk, energy use, and compute cost.

## Current Software Target

- Ubuntu 22.04
- ROS 2 Humble and Nav2
- Python 3.10
- Clearpath Jackal and Husky
- Clearpath/Gazebo for the ROS and navigation baseline
- HERCULES with Unreal Engine and AirSim/Cosys-AirSim for later photorealistic experiments

## Repository Conventions

- Keep ROS 2 packages in `ros2_ws/src/` and follow normal ROS 2 package conventions.
- Keep reusable ML code under `ml/` and separate it from ROS interfaces where practical.
- Keep robot configuration under `config/`, simulation assets under `simulation/`, reusable utilities under `scripts/`, and research documentation under `docs/`.
- Keep source, metadata, and small active artifacts in their designated repository directories; place bulk data according to `docs/DATA_MANAGEMENT.md`.
- Record architectural choices in `docs/DECISIONS.md`, current progress in `docs/CURRENT_STATUS.md`, and experiments according to `docs/EXPERIMENT_PROTOCOL.md` and `docs/EXPERIMENT_LOG.md`.
- Do not silently change the documented architecture or storage layout.

## Storage Policy

- Keep the Git repository, ROS 2 workspace, software, configuration, documentation, and small active data on the primary NVMe under `~/resource_aware_exploration/`.
- The approved bulk-data root is `/media/holetown/F0FD-3C17/Research-SAFiR/` on the existing FAT32 filesystem of `/dev/sda`; the directory is not yet created and requires explicit approval before creation.
- Never format, repartition, convert, repair, or otherwise modify `/dev/sda` at the filesystem or partition level. Never run `mkfs`, `fdisk`, `parted`, `wipefs`, filesystem conversion tools, or filesystem repair tools against it.
- Do not delete or modify unrelated data already on the secondary disk, create storage symlinks, or move repository/data files there without explicit approval.
- Keep individual files destined for the FAT32 filesystem below approximately 4 GB; splitting, segmentation, and chunking requirements are documented in `docs/DATA_MANAGEMENT.md`.

## Safety and Approval Gates

- Never send commands that can move a physical robot. Preparing commands or configuration is allowed, but physical motion requires explicit human execution or approval.
- Do not disable emergency stops, alter motor safety settings, or activate physical-robot controllers without explicit approval.
- Do not inspect, use, install, remove, update, or configure NVIDIA hardware, drivers, firmware, CUDA, cuDNN, `nvcc`, GPU packages, GPU environment settings, or GPU power/performance settings without explicit user approval.
- Do not use `sudo` or install, update, or remove system packages without explicit user approval.

## Working Method

1. Inspect existing code, documentation, configuration, and environment before editing.
2. Explain major architectural or dependency changes before implementation.
3. Make the smallest working change and keep components modular.
4. Preserve existing content and reproducibility; record dependencies and commands.
5. Build and test only the relevant components after meaningful code changes.
6. Document important experiments, results, failures, and decisions.
