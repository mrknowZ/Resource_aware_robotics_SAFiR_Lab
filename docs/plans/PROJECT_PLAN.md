# Project plan — Resource-Aware Off-Road Robotic Exploration Using Aerial Traversability Priors

Authority: [RESEARCH_SCOPE.md](RESEARCH_SCOPE.md) (D-017, 2026-10-13). Inputs and outputs: D-018,
[`../field/PAPER_INPUTS_OUTPUTS.md`](../field/PAPER_INPUTS_OUTPUTS.md). The paper-reproduction work packages
WP1–WP6 of 2026-09-14 are finished as a workstream. Their outputs are the aerial-prior component (R0), and the
old plan is in git at `c4a692e0`.

| Work package | Deliverable | Dependency / acceptance |
|---|---|---|
| R0: aerial prior and outcome predictor | Aerial terrain prior and the predictor of the 5 outputs (time, energy use/remaining battery, discovered area, traversability, risk) from the UAV view and (x, ẋ) | **Exists**, with limits recorded in RESEARCH_SCOPE.md. Reuse it; do not retrain it unless a later gate needs it |
| R1: resource monitor | ROS-free core that logs CPU, GPU, RAM, temperature, process timing and battery V/I/SoC to one timestamped file; a thin ROS 2 node around it | Runs in simulation and on recorded bags; rates and units recorded; nothing touches the GPU stack configuration (D-008) |
| R2: map, localization and discovered area | Occupancy/known-area map in HERCULES; one discovered-area definition (m²) used by every stage | Known area grows only from real sensor returns; unknown never counts as free; the same definition is used in labels and in evaluation |
| R3: frontier detection and B1 explorer | Frontier clusters on the map; classical explorer (area ÷ distance) driving in HERCULES | Expands known area, skips unreachable frontiers, stops on mission/time/return conditions |
| R4: terrain-aware utility (B2, B3) | U(f) with local traversability (B2), then aerial-prior predictions of time, traversability and risk (B3); hard risk gate | Infeasible or high-risk candidates are rejected before scoring; missing predictions fail closed |
| R5: resource terms and degraded modes (B4) | Energy use and remaining battery in U(f), return-energy reserve, rules for low battery or high compute load (lower inference rate, fewer candidates, return home); compute is logged per run, not an output | Explorer always keeps the return reserve in simulation tests; degraded-mode switches are logged with their cause |
| R6: HERCULES ablation | B0–B4 on the same maps, seeds and start poses, at several RA01 locations | Weights and thresholds frozen before test runs; results by location; failures reported |
| R7: supervised Jackal validation | Short human-approved Jackal runs of the best stage vs B1 | Simulation gates passed; human drives or approves every motion; predicted vs measured outcomes |

Order: R1 and R2 first (they can run in parallel), then R3 → R4 → R5 → R6 → R7. ML code stays ROS-free in `ml/`.
ROS 2 nodes go in `ros2_ws/` as small modular packages (`resource_monitor`, `frontier_detector`,
`resource_aware_planner`, `degraded_mode_manager`). Create a package only when its work package starts.

Report per run: the five outputs over the mission (time, energy used and remaining battery, discovered area,
traversability, risk exposure: minimum d_min and peak gyro/tilt), plus area per joule, path length, interventions,
return-home success, and the CPU/GPU/RAM/temperature log. Keep simulated and real results apart.

End date: 23 Oct 2026 (confirmed by the user). R6 and R7 depend on the time left.

## State (2026-10-21, simulation)
| Package | State |
|---|---|
| R0 | exists with limits (see RESEARCH_SCOPE.md) |
| R1 | logger exists and is tested; not yet a ROS 2 node |
| R2 | LiDAR map built while driving; equals the LiDAR area label on 16/16 drives |
| R3 | frontier detection and B1 run offline and in the simulator |
| R4 | B3 (aerial risk gate) runs; B2 missing |
| R5 | B4 reserve and online correction run; degraded modes not established |
| R6 | offline missions only (16 per policy); no full B0–B4 ablation |
| R7 | not started |
