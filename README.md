# Resource-Aware Off-Road Exploration

Research repository for Resource-Aware Robotics at SAFiR Lab.

This repository contains a staged research project for autonomous off-road
exploration with Clearpath Jackal and Husky unmanned ground vehicles. The
project combines ROS 2, Nav2, local robot sensing, aerial terrain priors,
terrain and energy prediction, resource monitoring, frontier exploration,
degraded operation, and simulation-to-real validation.

> This is a research implementation in progress, not a completed autonomous
> exploration system. The Gazebo Fortress/basic-navigation track is frozen at
> its current evidence state without a Phase 1 PASS. Phase 2 2.5D/3D
> traversability work is paused. HERCULES has received a diagnosis-only
> installation-readiness audit; it has not been installed, built, or run.

The authoritative current state is maintained in
[docs/CURRENT_STATUS.md](docs/CURRENT_STATUS.md). Planned architecture and
future results must not be interpreted as implemented capability.

## Research objective

The goal is to develop an exploration framework that maximizes useful area
coverage and information gain while accounting for:

- travel distance and mission time;
- terrain traversability and physical risk;
- terrain-dependent energy consumption;
- onboard CPU, memory, and inference cost;
- uncertainty in local and aerial predictions; and
- the energy reserve required to return safely.

Clearpath Jackal is the primary target platform and Clearpath Husky is the
secondary platform. The final system is intended to operate first in
simulation and later on real robots only after the required safety and
approval gates have passed.

The main research questions are:

1. How much do aerial terrain priors improve exploration efficiency beyond a
   local-only explorer?
2. How should terrain-dependent energy and compute costs affect frontier
   selection?
3. How should exploration degrade when energy or compute resources become
   constrained?
4. Which aerial representation among DINOv2, DINOv2 with JAFAR, and DINOv3 is
   most useful for global traversability prediction?

Model selection will be based on controlled experiments. DINOv2, JAFAR,
DINOv3, and the later learned models are planned work and are not currently
implemented in this repository.

## Intended planning method

For a feasible frontier candidate `f`, the planned classical utility is:

```text
U(f) = w_I I(f) - w_D D(f) - w_T T(f) - w_E E(f) - w_C C(f)
```

where:

- `I(f)` is expected information gain;
- `D(f)` is route-distance or travel cost;
- `T(f)` is traversability and terrain-risk cost;
- `E(f)` is predicted energy cost;
- `C(f)` is predicted computation cost; and
- each `w` is a documented, versioned experimental weight.

The highest-utility frontier is only a mission-level preference. Every
candidate remains subject to data-validity checks, uncertainty limits, return
energy, Nav2 feasibility, local costmaps, collision checking, controller
limits, and platform safety systems. A classical, interpretable planner will
be established before any reinforcement-learning or CMDP extension is
considered.

## System architecture

The design separates three information and control layers:

1. Local safety and navigation: LiDAR and camera observations, IMU, odometry,
   SLAM/localization, costmaps, controller feedback, and Nav2.
2. Long-range terrain priors: georeferenced aerial or satellite imagery,
   visual features, global traversability, uncertainty, and predicted route
   energy.
3. Mission and resource reasoning: frontier detection, resource state,
   utility scoring, degraded modes, and return-energy constraints.

```text
Aerial or satellite imagery              Onboard sensors and robot state
             |                                      |
             v                                      v
   Alignment and tiling                    Local perception and SLAM
             |                                      |
             v                                      v
     Visual feature models                  Costmaps, TF, and pose
             |                                      |
             v                                      |
Global traversability and uncertainty -----+----> Frontier candidates
                                                     |
Energy model -------------------------------+        |
Resource monitor ---------------------------+        |
                                                     v
                                      Resource-aware scorer
                                                     |
                                                     v
                                      Selected feasible frontier
                                                     |
                                                     v
                                      Nav2 planning and control
                                                     |
                                                     v
                                      Simulator or approved UGV
```

Local perception and Nav2 retain immediate motion-safety authority. An aerial
prior can make a route or frontier less desirable, but it cannot clear a
locally observed obstacle, bypass Nav2, or directly command a robot. The
system must retain a local-only fallback when aerial data or learned outputs
are missing, stale, uncertain, or outside their validated domain.

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for component boundaries,
interfaces, frame and timestamp requirements, degraded modes, and safety
authority.

## Current implementation and evidence

The only implemented ROS 2 package is
[`resource_aware_bringup`](ros2_ws/src/resource_aware_bringup). It provides the
repository-owned compatibility and safety configuration for the current
Clearpath Jackal J100, Gazebo Fortress, SLAM Toolbox, and Nav2 baseline.

Implemented package capabilities include:

- J100 Nav2 configuration for the selected simulated LiDAR and map topology;
- repository-owned namespace, map, TF, and sensor remapping;
- a conservative first-motion simulation profile;
- no-recovery behavior trees for the controlled test protocol;
- stationary and controlled-test launch wrappers;
- a passive map-freshness and topology probe;
- a simulation-only lifecycle and stop-confirmation watchdog;
- an RViz profile for TF, LiDAR, map, costmaps, and plans; and
- focused watchdog lifecycle, cleanup, and stop-confirmation tests.

The watchdog can request Nav2 cancellation and lifecycle pause after a
violation. It is not a hardware emergency stop and cannot guarantee a stop
after a total DDS, process, or platform failure.

The documented baseline environment is:

- Ubuntu 22.04.5;
- ROS 2 Humble;
- Python 3.10;
- Nav2 1.1.20;
- SLAM Toolbox 2.6.10;
- Gazebo Fortress 6.18; and
- the Clearpath ROS 2 simulation stack.

The authoritative Phase 1 evidence is:

| Gate | Result | Evidence summary |
|---|---|---|
| P1-A | PASS | The visible stationary simulation stack produced fresh map, TF, LiDAR, and costmap data; the required lifecycle nodes were active; the watchdog reached `READY`; no command was issued; teardown completed cleanly. |
| P1-B | NOT PASSED | One controlled 1.0 m simulation goal returned Nav2 `SUCCEEDED`, but the formal run was classified `aborted_for_safety` after watchdog stop confirmation timed out under the then-current contract. The correction has static test evidence, but no authoritative passing runtime revalidation is recorded. |
| P1-C through P1-H | Not completed | Longer simulation, map repeatability, real-robot stationary and motion tests, repeated trials, and simulation-to-real comparison remain incomplete. |
| Phase 1 PASS/freeze | Not eligible | The required Phase 1 gates have not all passed. The current track is operationally frozen by decision, not completed. |

The selected simulation baseline has validated LiDAR, IMU, GNSS, odometry,
TF, mapping, costmap, and Nav2 interfaces. A camera is not configured in this
baseline. Resource monitoring, traversability, aerial priors, energy models,
frontier exploration, degraded modes, HERCULES integration, and real-robot
validation remain unimplemented or incomplete.

## Development roadmap and required results

All future results in this table are targets. They have not been achieved
unless the current-status document explicitly says otherwise.

| Phase | Work | Required result or evidence | Current state |
|---|---|---|---|
| 1. System setup and baseline navigation | Clearpath ROS 2, Gazebo, SLAM, Nav2, safety protocol, CPU-side resource monitoring, and simulation-to-real comparison | Reproducible P1-A through P1-H evidence, recorded resource data, approved real-Jackal validation, comparison, and an explicit PASS/freeze decision | Official phase remains Phase 1; baseline track frozen without PASS |
| 2. Local traversability | Estimate terrain state from LiDAR geometry, camera data, slope, roughness, IMU, and vehicle response | A timestamped local traversability representation with confidence, ROS interfaces, offline/simulation evidence, and gated robot validation | Paused; not implemented |
| 3. Aerial feature pipeline | Align and tile aerial imagery; compare DINOv2, DINOv2 with JAFAR, and DINOv3 | Reproducible geospatial alignment plus a documented accuracy, latency, compute, and storage comparison | Planned |
| 4. Global traversability and uncertainty | Associate sparse robot observations with aerial features and predict terrain cost | Held-out spatial evaluation against simple baselines, calibrated uncertainty, failure analysis, and a ROS-consumable map | Planned |
| 5. Terrain-dependent energy | Model segment and route energy from terrain, slope, speed, turning, and platform state | A validated energy model that improves on a distance-only baseline and reports uncertainty and reserve assumptions | Planned |
| 6. Resource-aware exploration | Implement frontier detection, multi-cost scoring, return reserve, and degraded modes | B0-B4 comparisons that isolate the effect of traversability, aerial priors, energy, compute, uncertainty, and degraded operation | Planned |
| 7. HERCULES experiments | Add photorealistic terrain, aerial and ground vehicles, multimodal recording, and large-scale trials | A pinned, isolated, reproducible simulator integration followed by multi-environment experiments and planner ablations | Readiness audit only; installation blocked pending approvals |
| 8. Integrated real-world validation | Transfer the validated system to approved Jackal and Husky trials | Safety-reviewed field evidence, simulation-to-real analysis, final ablations, technical report, and research paper draft | Planned |

Every major phase follows the mandatory sequence defined in
[docs/PHASES.md](docs/PHASES.md):

1. simulation or offline validation;
2. real Jackal stationary validation;
3. approved, controlled real Jackal short-motion validation;
4. the phase experiment;
5. simulation-versus-real comparison;
6. documented PASS and phase freeze; and
7. explicit advancement to the next phase.

Simulation evidence alone does not complete a phase.

## Experimental baselines

The planned comparison adds one attributable capability at a time:

- B0: standard Nav2 point-to-point navigation;
- B1: classical frontier exploration;
- B2: local traversability-aware frontier exploration;
- B3: aerial-prior frontier exploration; and
- B4: complete resource-aware frontier exploration.

Ablations will separately test traversability, aerial priors, energy cost,
compute cost, uncertainty, and degraded-mode behavior. Comparisons must use
documented maps, initial conditions, budgets, seeds where applicable,
parameters, and termination conditions.

Primary evaluation metrics are:

- area coverage and useful information gained;
- mission time and path length;
- total energy and area covered per joule;
- success rate, human interventions, and return-home success;
- terrain-risk exposure and navigation failures;
- CPU use, RAM use, inference latency, and area per CPU-second; and
- uncertainty calibration and documented failure cases where applicable.

No numerical performance improvement is promised in advance. The research
result will be determined by the evidence collected under the common
protocol.

## Expected final outputs

If all phases and approval gates are completed, the project is intended to
produce:

- a reproducible ROS 2, Clearpath, Gazebo, SLAM, and Nav2 baseline;
- a local terrain traversability map and stable ROS interface;
- an empirical comparison of DINOv2, DINOv2 with JAFAR, and DINOv3;
- global aerial traversability and uncertainty maps;
- a terrain-aware route-energy model;
- a classical resource-aware frontier planner;
- normal, moderate-resource, and low-resource operating modes;
- Gazebo and HERCULES experiment datasets and results;
- approved Jackal and Husky simulation-to-real evidence;
- a component ablation study; and
- reproducibility documentation, a technical report, and a paper draft.

These are intended deliverables, not statements of current completion.

## Repository layout

```text
resource_aware_exploration/
|-- AGENTS.md                         Project operating and safety rules
|-- README.md                         Project overview and entry point
|-- docs/                             Plans, architecture, status, audits
|-- ros2_ws/
|   `-- src/
|       `-- resource_aware_bringup/   Implemented Phase 1 ROS 2 package
|-- experiments/                      Run-specific configurations and evidence
|-- results/                          Derived metrics and result summaries
|-- rosbags/                          Recording metadata; payloads stay outside Git
|-- config/                           Placeholder for shared configuration
|-- datasets/                         Placeholder for small manifests/active data
|-- features/                         Placeholder for derived-feature manifests
|-- literature/                       Placeholder for research references
|-- ml/                               Placeholder for non-ROS learning code
|-- scripts/                          Placeholder for reusable project utilities
`-- simulation/                       Placeholder for isolated simulator adapters
```

At present, several top-level directories contain only a tracked `.gitkeep`
placeholder. They define the intended structure but do not contain completed
modules. Generated ROS build products under `ros2_ws/build`,
`ros2_ws/install`, and `ros2_ws/log` are local artifacts and are intentionally
excluded from Git.

The source directory is `ros2_ws/src`. GitHub may display nested directories
with only one child as a compact path such as
`ros2_ws/src/resource_aware_bringup`; the source files are inside that path.

## Target environment and prerequisites

The current package is developed for:

- Ubuntu 22.04;
- ROS 2 Humble;
- Python 3.10;
- Nav2 and SLAM Toolbox;
- Clearpath ROS 2 packages; and
- Gazebo Fortress for the frozen baseline.

Reproducing the existing local J100 simulator also depends on the selected
Clearpath configuration under `/etc/clearpath`. That directory is host
configuration and must not be modified by project setup instructions.

HERCULES, Unreal Engine, AirSim/Cosys-AirSim, machine-learning dependencies,
and large datasets are not prerequisites for building the currently
implemented `resource_aware_bringup` package.

## Clone, dependency check, build, and test

Use a clean ROS 2 Humble terminal without Conda, Project-Zero, or unrelated
ROS workspace overlays. The commands below build and test only the currently
implemented ROS package; they do not install missing dependencies, launch a
simulator, or validate the complete planned system.

```bash
git clone https://github.com/mrknowZ/Resource_aware_robotics_SAFiR_Lab.git
cd Resource_aware_robotics_SAFiR_Lab

source /opt/ros/humble/setup.bash
cd ros2_ws

rosdep check --from-paths src --ignore-src

colcon build \
  --symlink-install \
  --packages-select resource_aware_bringup

source install/local_setup.bash

colcon test \
  --packages-select resource_aware_bringup

colcon test-result --verbose
```

`rosdep check` reports whether dependencies are already satisfied. It does not
install them. Review any missing dependency and its system impact before
installation.

The latest authoritative static validation recorded in
[docs/CURRENT_STATUS.md](docs/CURRENT_STATUS.md) reports 76 test-result records
with no errors, failures, or skips. The commands above have not been rerun as
part of adding this README.

Simulation launch and motion-producing commands are deliberately omitted from
this quick start because the Fortress track is frozen and its procedures are
safety-gated. Existing evidence and approved protocols are documented under
`docs/` and `experiments/`. No command in this README authorizes physical
robot motion.

## Planned ROS packages

The modular target architecture reserves the following responsibilities:

| Planned package | Responsibility | Current state |
|---|---|---|
| `resource_monitor` | Observe CPU, RAM, temperature, and execution timing | Not implemented |
| `aerial_prior` | Publish geospatial prior maps and metadata through ROS adapters | Not implemented |
| `traversability_mapper` | Produce local terrain observations and traversability maps | Paused; not implemented |
| `energy_model` | Adapt measured and predicted route energy to ROS interfaces | Not implemented |
| `frontier_detector` | Extract frontiers and candidate metadata | Not implemented |
| `resource_aware_planner` | Normalize utility terms, score candidates, and select a frontier | Not implemented |
| `degraded_mode_manager` | Apply explicit normal, moderate-resource, and low-resource policies | Not implemented |

Reusable training, inference, calibration, and evaluation code will live under
`ml/` and remain independent of a live ROS graph where practical. ROS packages
will expose narrow adapters and load versioned artifacts rather than duplicate
model logic.

## HERCULES integration status

HERCULES is intended for later photorealistic, aerial, ground, and
heterogeneous simulation. It is not currently installed or integrated.

- Authoritative source:
  [lunarlab-gatech/HERCULES](https://github.com/lunarlab-gatech/HERCULES)
- Paper:
  [HERCULES: An Open-Source Simulation Framework for Heterogeneous Multi-Robot SLAM, Collaborative Perception, and Exploration](https://arxiv.org/abs/2606.22756)
- Local audit status: `READY_WITH_BLOCKERS`

The readiness audit found direct ROS 2 code, but upstream Humble claims and
Iron-tested documentation are inconsistent and require isolated validation.
Unreal Engine 5.2.1, required compiler packages, a runnable minimal project,
and several interface and asset details remain missing or unresolved on this
workstation. GPU and Vulkan execution have not been validated. Husky support
is present upstream; Jackal is not included and requires a custom Unreal
vehicle, dynamics configuration, sensor setup, ROS naming/topic work, and a
REP-105/Nav2 frame adapter.

Any future HERCULES preparation must remain isolated from the frozen Fortress
workspace, preserve the existing NVIDIA/CUDA stack, and pass explicit approval
gates before system packages, Epic-authenticated downloads, large assets,
builds, or simulation runs are attempted. Exact versions, dependencies,
licenses, hardware findings, ROS topics, sensors, vehicle support, blockers,
and the proposed isolated layout are recorded in
[docs/HERCULES_READINESS.md](docs/HERCULES_READINESS.md).

## Data management and reproducibility

Important experiments must record:

- date and Git commit;
- robot or simulator and software environment;
- map, world, dataset, planner, and configuration versions;
- parameters, budgets, and random seeds where applicable;
- path length, mission time, area coverage, and energy;
- authorized CPU, GPU, RAM, timing, and temperature measurements;
- success, failure, intervention, and return-home results; and
- notes, anomalies, and links to raw and derived artifacts.

Large datasets, ROS bag payloads, model weights, Unreal assets, and generated
features do not belong in Git. Commit small manifests that record origin,
license, version, checksum, schema, coordinate frame, and the commands needed
to reproduce derived data. Raw data should remain immutable; derived data
must be reproducible from versioned inputs and code.

Code, environments, HERCULES/Unreal software, and active data belong on the
primary NVMe. The existing external FAT32 storage is approval-protected and
must not be reformatted, repaired, populated, or otherwise changed without
explicit approval. Its eventual project files must remain below the FAT32
per-file size limit. See
[docs/DATA_MANAGEMENT.md](docs/DATA_MANAGEMENT.md) for the authoritative
storage policy.

## Safety and approval boundaries

- Never automatically publish `/cmd_vel`, send `NavigateToPose`, activate a
  controller, change motor safety settings, or disable an emergency stop on a
  physical robot.
- Physical Jackal or Husky motion requires explicit human approval and human
  execution under an approved procedure.
- Motion-enabled simulation requires the documented protocol and visible
  Gazebo and RViz supervision.
- Local sensing, costmaps, collision checks, Nav2, controller constraints, and
  platform safeguards always override global or learned predictions.
- No GPU workload, NVIDIA driver or firmware change, CUDA or `nvcc` operation,
  or GPU-stack inspection is authorized without explicit approval under the
  current project decision.
- Do not modify `/opt/ros/humble`, `/etc/clearpath`, shell startup files, or the
  frozen Fortress/Nav2/watchdog baseline as an incidental setup step.

These rules apply even when a command is technically available on the
workstation.

## Development workflow

Before changing the project:

1. Read [AGENTS.md](AGENTS.md),
   [docs/CURRENT_STATUS.md](docs/CURRENT_STATUS.md), and
   [docs/PHASES.md](docs/PHASES.md).
2. Confirm that the intended phase or workstream is explicitly active.
3. Inspect the existing environment and code before changing either.
4. Make the smallest modular change that can produce useful evidence.
5. Build and test after meaningful changes.
6. Record dependencies, exact commands, parameters, and experiment results.
7. Add architecture-affecting choices to
   [docs/DECISIONS.md](docs/DECISIONS.md).
8. Preserve unrelated work and avoid committing generated or large artifacts.
9. Advance a phase only after all gates pass and an explicit PASS/freeze
   decision is documented.

## Documentation index

- [Project plan](docs/PROJECT_PLAN.md): objective, workstreams, baselines,
  metrics, and expected outputs.
- [Architecture](docs/ARCHITECTURE.md): control authority, data flow,
  components, interfaces, and degraded modes.
- [Development phases](docs/PHASES.md): sequential tasks and mandatory gates.
- [Current status](docs/CURRENT_STATUS.md): authoritative implementation and
  validation state.
- [Decision log](docs/DECISIONS.md): architecture, platform, safety, GPU, and
  storage decisions.
- [Experiment protocol](docs/EXPERIMENT_PROTOCOL.md): run preparation,
  execution, evidence, and classification rules.
- [Experiment log](docs/EXPERIMENT_LOG.md): summarized run history.
- [Data management](docs/DATA_MANAGEMENT.md): data classes, provenance,
  storage, and retention.
- [Environment audit](docs/environment_audit.md): workstation and dependency
  inventory.
- [HERCULES readiness](docs/HERCULES_READINESS.md): diagnosis-only integration
  and installation-readiness audit.
- [Codebase visualization](docs/CODEBASE_VISUALIZATION.md): repository and
  package structure.
- [Research gap](docs/RESEARCH_GAP.md): motivation and open research space.
- [Literature review](docs/LITERATURE_REVIEW.md): related work and supporting
  evidence.

## License status

The `resource_aware_bringup` ROS package declares the BSD-3-Clause license in
its package manifest. A repository-wide root license has not yet been added,
so the repository as a whole must not be described as BSD-3-Clause. Third-party
software, research code, datasets, Unreal Engine content, and simulation
assets retain their own licenses and terms.
