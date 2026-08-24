# Development Phases

## Phase 1 - Robotics Baseline

Goal:

Establish a completely working and reproducible Clearpath ROS 2 baseline.

Tasks:

- [ ] Audit development workstation
- [ ] Identify Ubuntu version
- [ ] Identify ROS version
- [ ] Identify GPU/CUDA
- [ ] Identify Clearpath packages
- [ ] Inspect Jackal configuration
- [ ] Inspect Husky configuration
- [ ] Create ROS 2 workspace
- [ ] Run Clearpath simulator
- [ ] Verify robot teleoperation
- [ ] Verify TF
- [ ] Verify odometry
- [ ] Verify LiDAR
- [ ] Verify IMU
- [ ] Verify camera
- [ ] Verify GPS if available
- [ ] Configure Nav2
- [ ] Navigate to simulated goal
- [ ] Record ROS bag
- [ ] Create resource_monitor
- [ ] Log CPU/RAM/GPU/temperature
- [ ] Record baseline experiment

Completion requirement:

A simulated Clearpath UGV must navigate autonomously with Nav2 while robot and computing-resource data are recorded.

---

## Phase 2 - Local Traversability

Goal:

Estimate terrain traversability using onboard sensors.

Potential inputs:

- LiDAR
- camera
- slope
- roughness
- vehicle response

Output:

local_traversability map.

---

## Phase 3 - Aerial Feature Pipeline

Goal:

Convert aerial imagery into useful visual features.

Pipeline:

GeoTIFF
-> coordinate transform
-> tiles
-> DINOv2
-> dense feature representation

Later add JAFAR.

---

## Phase 4 - Global Traversability

Goal:

Use sparse robot observations to predict global terrain cost.

Initial models:

- Random Forest
- XGBoost
- MLP

Advanced model:

- Gaussian Process Regression

Outputs:

- predicted traversability
- uncertainty map

---

## Phase 5 - Energy Model

Goal:

Predict energy consumption from terrain and robot state.

Inputs may include:

- distance
- slope
- terrain
- speed
- angular velocity
- turning
- robot platform

Output:

Joules per meter.

---

## Phase 6 - Resource-Aware Exploration

Goal:

Implement frontier scoring using:

- information gain
- distance
- traversability
- energy
- compute cost

Output:

resource_aware_planner ROS 2 package.

---

## Phase 7 - HERCULES

Goal:

Perform large-scale photorealistic off-road simulation.

Use:

- Unreal Engine
- HERCULES
- AirSim/Cosys-AirSim
- ROS 2

Collect:

- aerial imagery
- FPV imagery
- LiDAR
- depth
- segmentation
- position
- traversability labels

---

## Phase 8 - Real Robot Validation

Goal:

Validate the research system with Clearpath UGVs.

Primary robot:

Jackal

Secondary:

Husky

Compare simulation and real measurements.

Produce:

- experimental plots
- ablation study
- GitHub documentation
- technical report
- research paper draft
