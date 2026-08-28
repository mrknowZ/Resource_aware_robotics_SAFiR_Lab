


# Resource-Aware Off-Road Exploration

## Project

Research project for autonomous off-road exploration using Clearpath Jackal and Husky UGVs.

The system will combine:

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

## Research Goal

Develop a resource-aware exploration framework that maximizes useful area coverage while minimizing:

- energy consumption
- computational cost
- travel cost
- terrain risk

The final planner should consider:

Information Gain
Distance Cost
Traversability Cost
Energy Cost
Compute Cost

Conceptually:

Utility(frontier) =
InformationGain
- DistanceCost
- TraversabilityCost
- EnergyCost
- ComputeCost

## Development Phases

Phase 1:
Environment, Clearpath, Nav2 and resource monitoring baseline.

Phase 2:
Local terrain traversability estimation.

Phase 3:
Aerial/satellite image processing with DINOv2.

Phase 4:
Global aerial traversability prediction.

Phase 5:
Terrain-dependent energy prediction.

Phase 6:
Resource-aware frontier exploration.

Phase 7:
HERCULES large-scale simulation experiments.

Phase 8:
Real-world Jackal/Husky experiments and evaluation.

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

Packages will eventually include:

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

We are currently working on PHASE 1.

Do not implement DINOv2, JAFAR, reinforcement learning, or advanced aerial traversability until the basic ROS 2 / Clearpath / Nav2 baseline works.
