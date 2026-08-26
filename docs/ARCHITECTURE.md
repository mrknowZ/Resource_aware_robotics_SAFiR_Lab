# System Architecture

## Status and Scope

This document defines the intended modular architecture for the research system. It is a design target, not a claim that the components are implemented. During **Phase 1: System Setup and Baselines**, only the ROS 2/Clearpath/Nav2 simulation baseline and permitted CPU-side resource monitoring are in implementation scope.

## Safety and Authority Boundary

Nav2 and local perception own immediate navigation safety. Local sensor observations, costmaps, collision checking, controller constraints, and platform safety systems take precedence over aerial priors and learned predictions.

Aerial and global information supplies long-range prior information for frontier selection and route preference. It may raise a predicted terrain cost or make a frontier unattractive, but it must never clear a locally observed obstacle, bypass Nav2 feasibility checks, or directly command robot motion.

For a physical Jackal or Husky, this software architecture does not authorize motion. Any command that can move a physical robot requires explicit human execution or approval under the project safety procedures.

## Logical Data Flow

```text
 Aerial/satellite imagery                 Onboard sensors and state
           |                           LiDAR, camera, IMU, odometry
           v                                      |
 Geospatial alignment and tiling                   v
           |                              Local perception / SLAM
           v                                      |
 Candidate visual features                         v
 DINOv2 | DINOv2+JAFAR | DINOv3             Nav2 costmaps and pose
           |                                      |
           v                                      +------------------+
 Global traversability and uncertainty                               |
           |                                                         |
           +-------------> Frontier detector <-----------------------+
                                  |
 Energy model --------------------+---- Resource monitor
                                  |
                                  v
                    Resource-aware frontier scorer
                                  |
                       selected feasible frontier
                                  |
                                  v
                     Nav2 planning and control
                                  |
                                  v
                   Simulated or approved UGV trial
```

The online system must remain functional in a local-only mode when aerial imagery, learned features, or global predictions are unavailable, stale, or outside their validated domain.

## Planner Utility

For every feasible frontier \(f\), the intended classical utility is:

\[
U(f) = w_I I(f)
       - w_D D(f)
       - w_T T(f)
       - w_E E(f)
       - w_C C(f)
\]

where \(I\) is information gain, \(D\) is travel cost, \(T\) is traversability/risk cost, \(E\) is predicted energy cost, and \(C\) is compute cost. All terms must have documented definitions and normalization. Weights must be versioned with each experiment.

The highest-utility candidate is only a mission-level preference. Before execution, it remains subject to:

- data-validity and uncertainty checks
- frontier and map feasibility checks
- Nav2 global and local planning
- local costmaps and collision checking
- return-energy reserve and mission constraints
- degraded-mode rules

## Component Boundaries

### ROS 2 Integration Layer

The ROS workspace should contain small packages with clear responsibilities:

| Planned package | Responsibility | Must not own |
|---|---|---|
| `resource_monitor` | CPU/RAM/temperature/timing observations and resource state | frontier policy or motion control |
| `aerial_prior` | geospatial metadata, prior-map publication, and ROS adapters | feature-model training logic |
| `traversability_mapper` | local terrain observations and traversability-map interfaces | direct controller commands |
| `energy_model` | ROS adapter for energy observations and predictions | navigation safety |
| `frontier_detector` | frontier extraction and candidate metadata | final motion execution |
| `resource_aware_planner` | utility evaluation and frontier selection | local collision avoidance |
| `degraded_mode_manager` | resource-state policy and mode transitions | platform safety bypasses |

ROS messages and services should use explicit frames, timestamps, units, validity intervals, uncertainty fields where appropriate, and stable schemas. Nodes should expose parameters rather than embedding experiment-specific constants.

### ML and Data Layer

Reusable feature extraction, training, prediction, calibration, and evaluation code belongs under `ml/` and should not depend on a running ROS graph where practical. ROS packages should call these capabilities through narrow adapters or load versioned artifacts.

This separation should allow:

- offline training and evaluation on recorded datasets
- deterministic unit tests with ordinary data structures
- explicit model/version metadata
- reuse in ROS nodes without duplicating model logic
- replacement or comparison of DINOv2, DINOv2+JAFAR, and DINOv3 under one interface

Large raw data and generated artifacts do not belong inside ROS package source trees. Storage conventions and eventual HDD placement are governed by `docs/DATA_MANAGEMENT.md` after the device is verified.

## Major Interfaces

Exact message definitions will be chosen in the phase that implements each component. Conceptually, the architecture requires:

- **Local traversability:** pose/frame, terrain cost, confidence, spatial extent, timestamp
- **Aerial prior:** map/georeference, predicted cost, uncertainty, source/version, validity
- **Energy estimate:** route or segment identifier, predicted energy, uncertainty, reserve assumptions
- **Resource state:** CPU/RAM/temperature/timing observations, health/mode recommendation, timestamp
- **Frontier candidate:** location, expected information gain, route costs, feasibility, component scores
- **Planner decision:** selected frontier, normalized utility terms, weights, rejected candidates, reason

Interfaces should make missing or invalid data explicit. Silent substitution of stale global priors is not acceptable.

## Degraded Modes

Degraded behavior is planned as an explicit state machine rather than scattered ad hoc thresholds:

| Mode | Intended behavior |
|---|---|
| Normal | Full validated perception inputs, normal inference and replanning rates |
| Moderate-resource | Lower inference/replanning rates and fewer frontier candidates |
| Low-resource | Minimum safe local perception, exploration curtailed, return-home prioritized |

A return constraint will require:

\[
E_{remaining} > E_{return} + E_{reserve}
\]

If this condition cannot be maintained, exploration should stop and an approved return or safe-stop policy should take priority. Local safety processing must not be disabled to save compute.

## Simulation and Validation Boundaries

- **Clearpath/Gazebo:** ROS 2 bringup, frames, sensors, SLAM/localization, Nav2, and baseline navigation.
- **HERCULES:** later photorealistic terrain, aerial views, multimodal datasets, and large-scale experiments.
- **Real Jackal/Husky:** final validation only after simulation evidence, safety review, and explicit human authorization for motion.

Simulation adapters and real-robot adapters should share higher-level interfaces while keeping platform-specific launch, sensor, and safety configuration separate.

## Cross-Cutting Requirements

- deterministic timestamps and coordinate-frame handling
- parameter and configuration versioning
- recorded model/dataset provenance
- observable failure and fallback behavior
- no silent architecture changes
- tests at the ML/core boundary and ROS interface boundary
- experiment records linking commit, configuration, environment, metrics, and artifacts
- no GPU use or GPU-stack interaction without explicit user approval
