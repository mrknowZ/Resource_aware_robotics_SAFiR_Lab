# UAV-Assisted Terrain Awareness with DINO Features

## Project

Immediate research: UAV-assisted terrain-awareness reproduction and a DINOv2 comparison using Jackal field data and HERCULES. The broader resource-aware exploration system is deferred.

The broader roadmap (not all immediate implementation scope) includes:

- ROS 2
- Nav2
- local LiDAR/camera perception
- aerial/satellite traversability priors
- DINOv2
- JAFAR
- terrain and energy prediction
- resource monitoring
- frontier exploration
- degraded-mode planning
- HERCULES simulation
- real Jackal/Husky testing

## Target Environment

Primary development environment:

- Ubuntu 22.04
- ROS 2 Humble
- Python 3.10

Robots:

- Clearpath Jackal
- Clearpath Husky

Simulation:

- Clearpath simulator
- HERCULES
- Unreal Engine
- AirSim/Cosys-AirSim

Navigation:

- ROS 2
- Nav2

## Active Research Goal and Milestones

The immediate scope is reproducing UAV-assisted self-supervised terrain awareness and evaluating DINOv2 features against the paper's ResNet18 baseline. See docs/RESEARCH_SCOPE.md for authoritative requirements, docs/PROJECT_PLAN.md for work packages and docs/CURRENT_STATUS.md for evidence. Resource-aware exploration is deferred.

Milestones: data readiness; aligned labeled patches; ResNet18 baseline; DINOv2 comparison; offline terrain maps/routes; separately approved field evaluation. Original Phase 1 is not marked passed. D-013 allows parallel simulation/offline development. Do not interpret the old Phase-1-only restriction as blocking this user-approved scope.

HERCULES is the only future simulator; preserve Gazebo as frozen evidence (D-012). Desktop handles simulation/ML, field laptop RViz/recording, onboard Jackal existing drivers. Synthetic Husky results are not real Jackal results.

## Important Development Rules

Do not attempt to build the entire project at once.

Always:

1. Inspect existing code and environment first.
2. Explain major changes before implementing them.
3. Make the smallest working change.
4. Build and test after changes.
5. Keep ROS packages modular.
6. Keep ML code separate from ROS interfaces where practical.
7. Document commands and experiments.
8. Preserve reproducibility.
9. Record dependencies.
10. Do not silently change system architecture.

## Physical Robot Safety

Never automatically send commands that can move a physical robot.

Do not automatically:

- publish /cmd_vel to a physical robot
- execute NavigateToPose on a physical robot
- disable an emergency stop
- change motor safety configuration
- activate controllers that can cause movement

Prepare commands and configurations, but require human execution/approval for physical robot motion.

Simulation may be controlled automatically.

## ROS Development

Use normal ROS 2 package conventions.

Workspace:

ros2_ws/

Deferred broader-roadmap packages may eventually include:

- resource_monitor
- aerial_prior
- traversability_mapper
- energy_model
- frontier_detector
- resource_aware_planner
- degraded_mode_manager

Use:

colcon build

and run appropriate tests after meaningful code changes.

## Experiment Rules

Every important experiment should record:

- date
- Git commit
- robot/simulator
- environment
- planner
- parameters
- path length
- mission time
- area coverage
- energy
- CPU usage
- GPU usage
- RAM
- temperature
- success/failure
- notes

Store experiment outputs under:

experiments/
results/
## Token Efficiency

- Do not repeat project background already documented in the repository.
- Read existing documentation before asking for context.
- Prefer editing repository documentation over reproducing long content in chat.
- Terminal output should be summarized unless full output is required for debugging.
- Research tasks should save detailed evidence to files.
- Final responses should contain only:
  - result
  - evidence
  - blockers
  - files changed
  - next action

## Current Priority

Align and implement the paper/DINO workstream incrementally, starting with data validity and paired imagery. DINOv2 is a proposed extension, not yet a trained capability. Do not implement deferred frontier exploration, JAFAR, DINOv3 or RL as part of this scope. Do not claim field evidence from another AI's report is locally verified. A 50 Hz IMU cannot reproduce a 1–30 Hz label band unchanged.
