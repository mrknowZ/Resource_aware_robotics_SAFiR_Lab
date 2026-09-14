# Paper reproduction and DINO implementation plan

Active scope: [RESEARCH_SCOPE.md](RESEARCH_SCOPE.md). The user approved aligning this project with paper reproduction and a DINO extension on 2026-09-14. Preparatory label code and HERCULES configurations exist; the dataset/model pipeline is incomplete.

## Reproduction versus extension

[Fortin et al., version 2](https://arxiv.org/html/2409.18253v2) provides the reference method. Retain its ResNet18 baseline. Add a frozen DINOv2 feature/regression comparison as a distinct project experiment, with shared splits and labels. See PROJECT_PLAN.md for acceptance criteria.

1. Validate paired image/pose/IMU collection and calibration separately for simulation and Jackal.
2. Implement traceable terrain patch extraction in `ml/aerial_features/`.
3. Validate and use existing `ml/terrain_costs/` label math. Configure platform-specific patch size/windows and valid sample bands.
4. Implement baseline training/evaluation in `ml/traversability/`.
5. Implement feature extraction in `ml/dinov2/` with a pinned checkpoint and preprocessing contract.
6. Produce held-out maps and evaluate routes offline before adding any ROS execution adapter.

A methods adaptation must document deviations: robot footprint, speed, IMU bandwidth, image resolution, pose precision, synchronization and synthetic physics. Do not copy the paper's driving speed onto Jackal. Do not claim energy reproduction without measured current/voltage.

## Open technical decisions

Exact DINO checkpoint/input policy; field aerial camera and georeferencing source; valid Jackal IMU frequency band; data grouping and site holdout; resource budget; selected HERCULES terrain with stable vehicle physics. These affect implementation and must be recorded when resolved; they do not block this documentation alignment.

The [earlier detailed method notes and proposal](archive/pre_dino_alignment_20260914/reimpl_uav_terrain_awareness_PLAN.md) are historical reference. Their blanket approval questions, proposed energy proxy and controller suggestions are not current requirements. Use the active scope and safety rules instead.
