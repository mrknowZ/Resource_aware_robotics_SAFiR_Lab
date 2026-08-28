# Development Phases

This roadmap is sequential. Only Phase 1 is active; Phases 2-8 are planned and must not be implemented automatically. A phase advances when its completion gate is demonstrated and documented, not merely when its checklist has been started.

## Phase 1: System Setup and Baselines

**Status:** Active

**Goal:** Establish a reproducible CPU-only Clearpath ROS 2 simulation and Nav2 baseline with system-resource monitoring.

**Planned work:**

- [x] Audit the development workstation without changing the system
- [x] Confirm a clean ROS 2 Humble environment without unrelated workspace overlays
- [x] Document the selected Clearpath/Gazebo baseline and launch configuration
- [x] Create the repository ROS 2 workspace and validate an empty colcon build (0 packages)
- [x] Verify simulated Jackal and/or Husky bringup
- [x] Verify TF, odometry, and configured simulated sensor topics
- [x] Verify bounded no-motion SLAM Toolbox scan, map, and TF behavior
- [x] Resolve the packaged J100 Nav2 `lidar2d_0`/root-map incompatibility with the repository-owned `resource_aware_bringup` package
- [x] Verify bounded no-motion Nav2 runtime compatibility in simulation
- [x] Define and statically review the first controlled-motion Nav2 simulation protocol
- [ ] Record a reproducible controlled simulated navigation run
- [ ] Create a modular `resource_monitor` package
- [ ] Log CPU, RAM, temperature, process timing, and mission data without interacting with the GPU stack
- [x] Record the simulator smoke-test baseline, parameters, commands, and results

**Current Phase 1 state:** The repository-owned `resource_aware_bringup` package has passed static/build validation and a no-motion runtime validation with active Nav2 lifecycle servers, live `/map` and lidar3d costmap subscriptions, populated local/global costmaps, valid TF, available navigation actions, no nonzero command observed, stationary odometry, and clean shutdown. The first controlled-motion protocol was statically re-reviewed on 2026-08-28 without launching any runtime, but its execution is blocked because the current 1.0 m/s linear and effective 1.0 rad/s angular limits exceed the first-test review range and no temporary safety profile has been approved. No navigation goal has been sent, so controlled/autonomous navigation and the Phase 1 completion gate remain unverified.

**Completion gate:** A simulated Clearpath UGV autonomously completes a documented Nav2 task while navigation and permitted CPU-side resource data are recorded reproducibly. No physical robot motion is part of this gate.

---

## Phase 2: Local Terrain Traversability

**Status:** Planned

**Goal:** Estimate local terrain traversability from onboard sensing and robot response.

**Candidate inputs:**

- LiDAR geometry, slope, and roughness
- camera observations
- odometry and IMU response
- commanded versus achieved motion
- platform-specific state

**Planned outputs:**

- a local traversability map with documented units and confidence
- a ROS-facing interface usable by Nav2 and data logging
- evaluation against labeled or physically measured terrain

**Completion gate:** The local estimate improves a defined traversability or navigation metric over a geometry-only/local-costmap baseline in repeatable simulation trials.

---

## Phase 3: Aerial Feature Pipeline

**Status:** Planned

**Goal:** Build a reproducible geospatial feature pipeline and compare aerial representations without assuming a winner.

**Planned work:**

- define imagery provenance, coordinate reference systems, and tiling
- align robot observations with aerial pixels or tiles
- extract and cache comparable DINOv2, DINOv2 with JAFAR, and DINOv3 features
- compare resolution, predictive utility, latency, storage, and robustness
- document CPU/GPU execution requirements before any model execution; GPU use remains prohibited without explicit approval

**Completion gate:** A versioned dataset can be transformed reproducibly into aligned feature products, and the three candidate feature approaches have a documented comparison protocol.

---

## Phase 4: Global Aerial Traversability Prediction

**Status:** Planned

**Goal:** Use sparse robot observations and aerial features to predict terrain cost beyond the locally observed area.

**Candidate baselines:**

- Random Forest
- XGBoost
- MLP
- Gaussian Process Regression or another uncertainty-aware method after baseline models

**Planned outputs:**

- predicted global traversability map
- calibrated uncertainty or confidence map
- fallback behavior for absent, stale, or out-of-distribution priors

**Completion gate:** Held-out spatial evaluation demonstrates predictive value beyond simple geographic or image-only baselines, with uncertainty and failure cases reported.

---

## Phase 5: Terrain-Dependent Energy Prediction

**Status:** Planned

**Goal:** Predict energy consumption from terrain, route geometry, motion, and robot state.

**Candidate inputs:**

- path distance and slope
- terrain representation
- linear and angular speed
- turning behavior
- voltage, current, power, and accumulated energy
- robot platform and payload configuration

**Planned outputs:**

- energy-per-metre and route-energy estimates
- prediction uncertainty and platform-specific calibration
- estimated return energy plus a configurable safety reserve

**Completion gate:** The model outperforms a distance-only energy baseline on held-out routes and provides sufficiently calibrated route estimates for planner experiments.

---

## Phase 6: Resource-Aware Frontier Exploration

**Status:** Planned

**Goal:** Implement and evaluate a classical, interpretable frontier planner using information gain, travel cost, traversability, energy, and compute cost.

**Planned capabilities:**

- frontier detection and candidate filtering
- weighted utility scoring
- feasibility and return-energy constraints
- local-only fallback when aerial priors are unavailable
- normal, moderate-resource, and low-resource modes
- rate and workload adaptation under compute constraints

**Completion gate:** In controlled simulation, the planner is compared with B0-B3 baselines and demonstrates measurable benefit on predefined coverage, energy, compute, risk, or mission-success metrics. RL/CMDP is not a prerequisite and will not replace this baseline before it is validated.

---

## Phase 7: HERCULES Large-Scale Simulation

**Status:** Planned

**Goal:** Evaluate the system in large, photorealistic off-road environments with aerial and onboard viewpoints.

**Planned environment:**

- Unreal Engine
- HERCULES
- AirSim/Cosys-AirSim
- ROS 2 integration

**Candidate data products:**

- georeferenced aerial imagery
- first-person imagery
- LiDAR, depth, and segmentation
- pose and vehicle response
- traversability and energy labels

**Completion gate:** A documented multi-environment campaign produces reproducible datasets and statistically meaningful comparisons of the staged planners and ablations.

---

## Phase 8: Real Jackal/Husky Validation

**Status:** Planned

**Goal:** Validate simulation findings on Clearpath UGVs under approved, human-supervised safety procedures.

**Sequence:**

1. Complete simulation and safety-review gates.
2. Validate sensing and logging without autonomous motion.
3. Conduct explicitly approved, supervised Jackal trials.
4. Extend to Husky where justified.
5. Compare simulation and real measurements.

**Planned outputs:**

- experimental plots and statistical comparisons
- feature and planner ablations
- simulation-to-real analysis
- documented failures and interventions
- technical report and research paper draft

**Completion gate:** Approved real-world trials reproduce the core safety, navigation, and resource-aware findings with complete experiment records. No command capable of moving a physical robot may be executed automatically.
