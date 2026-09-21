# UAV-Assisted Terrain Awareness — Visual Guide

Updated for the paper reproduction plus **DINOv2 and DINOv3 comparison**. The paper baseline is ResNet18. Original Phase 1 is not passed; active work is M1 follow-up with M2/M3 software fixture-tested.

Legend: green = observed component/evidence; blue = implemented software (not validated research results); yellow = unresolved requirement; gray dashed = planned. Arrows describe intended data flow, not proof that end-to-end collection/training works.

Open this document in VS Code Markdown Preview (`Ctrl+Shift+V`) with Mermaid enabled. Sources are in [diagrams/](diagrams/README.md).

## 1. Machine roles and system

Source: [01_system_architecture.mmd](diagrams/01_system_architecture.mmd)

```mermaid
flowchart LR
    classDef verified fill:#d8f3dc,stroke:#2d6a4f,color:#102a1d
    classDef software fill:#dcecff,stroke:#315d9c,color:#10284a
    classDef pending fill:#fff3bf,stroke:#b08900,color:#3d3300
    classDef future fill:#eeeeee,stroke:#777,color:#333,stroke-dasharray:5 5

    subgraph FIELD["Field system"]
      ROBOT["Jackal onboard<br/>Existing sensor drivers"]:::verified
      LAPTOP["Field laptop<br/>RViz and recording"]:::verified
      UAV["UAV image acquisition<br/>Calibration and synchronization pending"]:::pending
      ROBOT --> LAPTOP
    end
    subgraph DESKTOP["Desktop: simulation and ML"]
      AUDIT["Bag integrity and sensor checks<br/>Stationary bag checked; issues remain"]:::software
      HERC["HERCULES<br/>Synthetic physics and capture validation pending"]:::pending
      DATA["Aligned patches + Mz/Momega<br/>Site splits; real/synthetic separation"]:::software
      BASE["Paper baseline<br/>Constant + ResNet18"]:::software
      DINOS["Feature comparisons<br/>DINOv2 and DINOv3 planned"]:::future
      EVAL["Held-out metrics<br/>Terrain maps and offline routes"]:::future
      AUDIT --> DATA
      HERC --> DATA
      DATA --> BASE --> EVAL
      DATA --> DINOS --> EVAL
    end
    LAPTOP --> AUDIT
    UAV --> DATA
    EVAL --> GATE["Human-approved field validation<br/>Local obstacle and motor safety authority"]:::future
    HIST["Historical Gazebo/Nav2 evidence<br/>Frozen; original Phase 1 not passed"]:::future
    DEFER["Resource-aware frontier exploration<br/>Deferred broader objective"]:::future
    EVAL -. later research .-> DEFER
```

## 2. Milestones and paper data flow

Source: [10_active_terrain_awareness.mmd](diagrams/10_active_terrain_awareness.mmd)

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

## 3. ResNet18, DINOv2 and DINOv3 comparison

Source: [09_future_research_architecture.mmd](diagrams/09_future_research_architecture.mmd)

```mermaid
flowchart TD
    classDef verified fill:#d8f3dc,stroke:#2d6a4f,color:#102a1d
    classDef software fill:#dcecff,stroke:#315d9c,color:#10284a
    classDef pending fill:#fff3bf,stroke:#b08900,color:#3d3300
    classDef future fill:#eeeeee,stroke:#777,color:#333,stroke-dasharray:5 5

    INPUT["M2 accepted patch dataset<br/>Same labels and site splits"]:::pending
    INPUT --> C["Training-label mean<br/>Constant baseline"]:::software
    INPUT --> R["Paper baseline: ResNet18<br/>One regressor per metric"]:::software
    INPUT --> V2["DINOv2 frozen features<br/>Matched regression head"]:::future
    INPUT --> V3["DINOv3 frozen features<br/>Matched regression head"]:::future
    C --> E
    R --> E
    V2 --> E
    V3 --> E
    E["Test once after validation selection<br/>RMSE / MAE by metric and site<br/>Latency, memory, training cost"]:::future
    CONTROL["Pin checkpoints, licenses, preprocessing<br/>Document feature dimensions and budgets<br/>Repeat seeds; training-only normalization"]:::pending
    CONTROL --> E
    E --> MAP["Terrain-cost grid and validity masks"]:::future
    MAP --> ROUTE["Offline route comparison<br/>Distance-only vs terrain-cost"]:::future
    ROUTE --> HUMAN["Separately approved field evaluation"]:::future
    NOTE["DINOv2 / DINOv3 are project extensions<br/>No superiority or trained result claimed"]:::pending
    NOTE -. interpretation .-> E
```

## 4. Code and planned feature adapters

Source: [07_package_structure.mmd](diagrams/07_package_structure.mmd)

```mermaid
flowchart TD
    classDef verified fill:#d8f3dc,stroke:#2d6a4f,color:#102a1d
    classDef software fill:#dcecff,stroke:#315d9c,color:#10284a
    classDef pending fill:#fff3bf,stroke:#b08900,color:#3d3300
    classDef future fill:#eeeeee,stroke:#777,color:#333,stroke-dasharray:5 5

    ROOT["Repository"]:::verified
    ROOT --> DOCS["docs/<br/>Scope, milestones, evidence"]:::verified
    ROOT --> ROS["ros2_ws/src/resource_aware_bringup/<br/>Existing ROS integration"]:::verified
    ROOT --> ML["ml/"]:::verified
    ML --> AUDIT["data_readiness/<br/>Offline bag audit"]:::software
    ML --> PATCH["aerial_features/<br/>Calibrated planar patch pipeline"]:::software
    ML --> LABEL["terrain_costs/<br/>Mz and Momega math"]:::software
    ML --> BASE["traversability/<br/>Constant and ResNet18 baseline"]:::software
    ML --> D2["dinov2/<br/>Planned feature adapter"]:::future
    ML --> D3["dinov3/<br/>Planned feature adapter"]:::future
    ROOT --> SIM["simulation/hercules/<br/>Partial simulator integration"]:::pending
    ROOT --> EVIDENCE["experiments/ and results/<br/>Field validation and fixture evidence"]:::verified
    ROOT --> RAW["rosbags/ and datasets/<br/>Raw provenance and future paired data"]:::pending
    ROOT --> CONFIG["config/terrain_awareness/<br/>Versioned pipeline settings"]:::software
```

## Current next action

Keep the indoor stationary bag for diagnosis. Resolve IMU TF ownership, gyro offset, clock timing and sample-band support. Then acquire new human-approved outdoor moving runs paired with calibrated UAV imagery. GNSS is reportedly repaired; current indoor reception is unavailable and outdoor fix/accuracy verification is deferred. Do not change GNSS settings merely because the robot is inside.

A stationary bag does not supply travel-window terrain labels. M2/M3 research acceptance and all M4 results remain pending. See [current status](../status/CURRENT_STATUS.md), [scope](../plans/RESEARCH_SCOPE.md), and [field validation](../experiments/20260914_field_desktop_validation/report.md).

## Historical baseline

Diagrams 02–06 and 08 preserve the earlier Gazebo/Nav2 implementation and gate chronology. They are historical references, not current run instructions. Earlier versions of the replaced diagrams and their image exports are under [archive/pre_paper_dinov3/](diagrams/archive/pre_paper_dinov3/). Gazebo stays frozen; resource-aware frontier exploration remains deferred.
