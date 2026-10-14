# UAV-assisted terrain-awareness architecture

> **2026-10-13 (D-017):** this diagram is the aerial-prior component (R0) of the resource-aware explorer. The
> target system flow is in `../plans/RESEARCH_SCOPE.md` and `../plans/OFFROAD_NAVIGATION_SEQUENCE_2026-10-12.md`.

See [active scope](../plans/RESEARCH_SCOPE.md). This is an implementation target; only the components labeled implemented in ../status/CURRENT_STATUS.md should be treated as available.

```mermaid
flowchart TD
    classDef verified fill:#d8f3dc,stroke:#2d6a4f,color:#102a1d
    classDef software fill:#dcecff,stroke:#315d9c,color:#10284a
    classDef pending fill:#fff3bf,stroke:#b08900,color:#3d3300
    classDef future fill:#eeeeee,stroke:#777,color:#333,stroke-dasharray:5 5

    FIELD["Real Jackal stationary bag<br/>Downloaded and decoded"]:::verified
    CHECK["M1 follow-up<br/>IMU TF ownership, gyro bias, clock, sampling"]:::pending
    OUTSIDE["New outdoor moving collection<br/>Human approved and supervised"]:::future
    UAV["Paired UAV imagery<br/>Calibration, timestamps, metric pose"]:::pending
    SIM["HERCULES synthetic capture<br/>Vehicle physics validation pending"]:::pending
    FIELD --> CHECK --> OUTSIDE
    OUTSIDE --> PAIR
    UAV --> PAIR
    SIM --> PAIR
    PAIR["Validated synchronized inputs<br/>Keep real and synthetic domains separate"]:::pending
    PATCH["M2 terrain-aligned patches<br/>Offline planar software fixture-tested"]:::software
    LABEL["M2 Mz and Momega labels<br/>Valid IMU band, axes and travel windows"]:::software
    PAIR --> PATCH
    PAIR --> LABEL
    PATCH --> SPLIT
    LABEL --> SPLIT
    SPLIT["Site-grouped train / validation / test<br/>No overlapping patch leakage"]:::software
    SPLIT --> BASE
    SPLIT --> D2
    SPLIT --> D3
    BASE["M3 constant + ResNet18 baseline<br/>Software fixture-tested; research training pending"]:::software
    D2["M4 DINOv2 features + regression<br/>Planned"]:::future
    D3["M4 DINOv3 features + regression<br/>Planned"]:::future
    BASE --> COMPARE
    D2 --> COMPARE
    D3 --> COMPARE
    COMPARE["Matched held-out evaluation<br/>Accuracy, data efficiency, latency, memory"]:::future
    COMPARE --> MAP["M5 terrain-cost maps<br/>Uniform-cost vs terrain-cost offline routes"]:::future
    MAP --> FIELDTEST["M6 separately approved field evaluation<br/>Local navigation and hardware safety retained"]:::future
```

## Boundaries

- Capture and ROS adapters: existing `ros2_ws/src/resource_aware_bringup/` and `simulation/hercules/`. Field topic names must be discovered; simulation namespace assumptions do not apply to real robots.
- Alignment and patch extraction: implemented offline planar adapter in `ml/aerial_features/`, tested on fixtures; calibration must be supplied. No ROS dependency in core math.
- Label computation: implemented `ml/terrain_costs/`; validate rate, units, gravity handling, axis convention and windows before real use.
- DINO embedding: planned `ml/dinov2/` and `ml/dinov3/`; record checkpoint hash, package versions, preprocessing, pooling and frozen policy.
- Baseline/regression/evaluation: implemented ResNet18/constant software in `ml/traversability/`, fixture tested; no research training yet. Share splits and metric definitions across backbones.
- ROS cost-map interfaces: future implementation after offline schema validation; do not invent a currently available package or topic.

Every sample needs run/site/platform identity, patch ID, image timestamp, coordinate convention, pose/calibration provenance, label window/band and data validity. No data from the same physical patch may cross split boundaries. Reject stale/unregistered predictions; an aerial prior cannot clear a local obstacle or publish actuator commands.

Resource-aware frontier selection and degraded modes remain a deferred architecture, retained in the [historical architecture](ARCHITECTURE.md). Existing files and installed robot configuration are preserved.
