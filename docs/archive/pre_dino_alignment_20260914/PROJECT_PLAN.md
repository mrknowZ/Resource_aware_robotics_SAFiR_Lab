# Resource-Aware Off-Road Exploration Project Plan

## Project Status

The project is currently in **Phase 1: System Setup and Baselines**. Later-phase components described here are planned research work and must not be implemented until their prerequisites and phase gates are satisfied.

## Research Objective

Develop an autonomous exploration framework for Clearpath Jackal and Husky UGVs that maximizes useful area coverage while accounting for travel distance, terrain risk, energy use, and onboard computation. The system will combine local robot sensing with aerial or satellite priors, but local perception and Nav2 will retain responsibility for immediate motion safety.

The primary research questions are:

1. How much do aerial terrain priors improve exploration efficiency beyond local-only exploration?
2. How can terrain-dependent energy and compute costs be incorporated into frontier selection?
3. How should exploration degrade as energy or compute resources become constrained?
4. Which aerial representation among DINOv2, DINOv2 with JAFAR, and DINOv3 is most useful for global traversability prediction?

## Target Platforms

- Development: Ubuntu 22.04, ROS 2 Humble, Python 3.10
- Robots: Clearpath Jackal (primary) and Clearpath Husky (secondary)
- Baseline simulation: Clearpath/Gazebo with Nav2
- Photorealistic and aerial simulation: HERCULES with Unreal Engine and AirSim/Cosys-AirSim
- Final validation: real Jackal and Husky experiments after simulation gates are met

## System Concept

The system has three information layers:

1. **Local safety and navigation:** LiDAR/camera perception, odometry, IMU, local costmaps, controller feedback, and Nav2.
2. **Long-range priors:** aerial or satellite imagery, terrain features, predicted traversability, uncertainty, and predicted route energy.
3. **Mission and resource reasoning:** frontier detection, resource monitoring, utility scoring, degraded modes, and return-energy constraints.

The aerial/global layer informs long-range frontier ranking. It is not a substitute for local obstacle detection, Nav2 costmaps, controller safeguards, or physical-robot safety procedures. The detailed component boundaries and data flow are defined in [ARCHITECTURE.md](ARCHITECTURE.md).

## Planner Objective

For each feasible frontier candidate \(f\), the planned classical frontier scorer is:

\[
U(f) = w_I I(f)
       - w_D D(f)
       - w_T T(f)
       - w_E E(f)
       - w_C C(f)
\]

where:

- \(I(f)\): expected information gain
- \(D(f)\): travel-distance or path cost
- \(T(f)\): traversability and terrain-risk cost
- \(E(f)\): predicted energy cost
- \(C(f)\): predicted compute cost
- \(w_I, w_D, w_T, w_E, w_C\): documented experimental weights

The selected frontier is \(f^* = \arg\max_f U(f)\), subject to feasibility, Nav2 planning, safety constraints, and a return-energy reserve. Classical, interpretable resource-aware frontier planning will be established before considering RL or CMDP methods.

## Technical Workstreams

### Robotics Baseline

Establish a reproducible ROS 2, Clearpath, Gazebo, Nav2, SLAM, sensor, and resource-monitoring baseline. This is the only active implementation workstream during Phase 1.

### Local Traversability

Estimate terrain condition from onboard sensing and vehicle response. Candidate evidence includes LiDAR geometry, camera observations, slope, roughness, and platform response. The output will be a local traversability representation consumable by navigation and later learning pipelines.

### Aerial Feature Pipeline

Georeference and tile aerial imagery, then evaluate DINOv2, DINOv2 with JAFAR, and DINOv3 representations under a common protocol. Model choice will be evidence-based rather than assumed in advance.

### Global Traversability and Uncertainty

Associate sparse robot measurements with aerial features and learn global terrain-cost predictions. Initial interpretable baselines may include Random Forest, XGBoost, or an MLP; uncertainty-aware methods such as Gaussian Process Regression can be evaluated after the baseline is working.

### Terrain-Dependent Energy

Model energy per metre or route energy from terrain, slope, speed, turning, platform state, and measured electrical data. Route-level estimates will later contribute to frontier utility and return-home checks.

### Resource-Aware Exploration

Combine information gain, distance, traversability, energy, and compute estimates in an interpretable frontier scorer. Resource state will also determine inference frequency, planning frequency, candidate count, and degraded-mode behavior.

### Simulation and Real-World Validation

Use Clearpath/Gazebo for ROS/Nav2 baseline testing and HERCULES for larger photorealistic and aerial experiments. Real Jackal/Husky validation follows successful simulation, safety review, and explicit human control of any motion-producing commands.

## Baselines and Comparisons

The intended staged comparison is:

- **B0:** Standard Nav2 point-to-point navigation
- **B1:** Classical frontier exploration
- **B2:** Local traversability-aware frontier exploration
- **B3:** Aerial-prior frontier exploration
- **B4:** Full resource-aware frontier exploration

Each new baseline should add one clearly attributable capability. Ablations should separately evaluate traversability, aerial priors, energy cost, compute cost, uncertainty, and degraded-mode behavior.

## Evaluation Metrics

Primary mission metrics:

- area coverage and useful information gained
- mission time and path length
- total energy and area per joule
- success rate, interventions, and return-home success
- terrain-risk exposure and navigation failures
- CPU usage, RAM usage, inference latency, and area per CPU-second

Additional metrics may be introduced when a later phase requires them, but definitions, units, sampling rates, and aggregation methods must be recorded before comparison.

## Execution Principles

- Advance one phase at a time using the gates in [PHASES.md](PHASES.md).
- Keep ROS integration modular and keep reusable ML/model logic separate from ROS nodes.
- Preserve a local-only fallback when aerial data or learned predictions are missing or stale.
- Version configurations, parameters, datasets, model artifacts, and evaluation scripts.
- Record important experiments using the repository experiment protocol and log.
- Record architecture-affecting choices in `docs/DECISIONS.md` before implementation.
- Do not treat planned architecture as implemented capability.

## Expected Research Outputs

- reproducible ROS 2 and simulation baseline
- local traversability mapping component
- benchmarked aerial feature representations
- global traversability and uncertainty maps
- terrain-dependent energy model
- classical resource-aware frontier planner and degraded modes
- Clearpath/Gazebo and HERCULES experiment results
- real-robot validation results after simulation approval gates
- ablation study, technical documentation, and research paper draft
