# UAV-assisted terrain-awareness architecture

See [active scope](RESEARCH_SCOPE.md). This is an implementation target; only the components labeled implemented in CURRENT_STATUS.md should be treated as available.

```mermaid
flowchart TD
  A[UAV imagery + calibration] --> P[Time/pose alignment and terrain patches]
  G[Jackal or HERCULES pose + IMU] --> P
  G --> L[Mz / Momega labels]
  P --> D[Grouped dataset: real and synthetic separated]
  L --> D
  D --> R[ResNet18 baseline]
  D --> F[DINOv2 features + regression]
  R --> E[Held-out evaluation]
  F --> E
  E --> M[Terrain cost maps + validity masks]
  M --> O[Offline route evaluation]
  O --> V[Separately approved navigation integration]
  S[Local sensors / collision checks / platform safety] --> V
```

## Boundaries

- Capture and ROS adapters: existing `ros2_ws/src/resource_aware_bringup/` and `simulation/hercules/`. Field topic names must be discovered; simulation namespace assumptions do not apply to real robots.
- Alignment and patch extraction: planned `ml/aerial_features/`, no ROS dependency in core math.
- Label computation: implemented `ml/terrain_costs/`; validate rate, units, gravity handling, axis convention and windows before real use.
- DINO embedding: planned `ml/dinov2/`; record checkpoint hash, package versions, preprocessing, pooling and frozen policy.
- Baseline/regression/evaluation: planned `ml/traversability/`; share splits and metric definitions across backbones.
- ROS cost-map interfaces: future implementation after offline schema validation; do not invent a currently available package or topic.

Every sample needs run/site/platform identity, patch ID, image timestamp, coordinate convention, pose/calibration provenance, label window/band and data validity. No data from the same physical patch may cross split boundaries. Reject stale/unregistered predictions; an aerial prior cannot clear a local obstacle or publish actuator commands.

Resource-aware frontier selection and degraded modes remain a deferred architecture, retained in the [historical architecture](archive/pre_dino_alignment_20260914/ARCHITECTURE.md). Existing files and installed robot configuration are preserved.
