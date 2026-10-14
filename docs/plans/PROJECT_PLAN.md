# Project plan — resource-aware off-road exploration

Authority: [RESEARCH_SCOPE.md](RESEARCH_SCOPE.md) (D-017, 2026-10-13). The paper-reproduction work packages
WP1–WP6 of 2026-09-14 are finished as a workstream. Their outputs are the aerial-prior component (R0), and the
old plan is in git at `c4a692e0`.

| Work package | Deliverable | Dependency / acceptance |
|---|---|---|
| R0: aerial prior and outcome predictor | Aerial terrain cost (Mz/Mω) and the supervisor's T/E/A/V/R predictor | **Exists**, with limits recorded in RESEARCH_SCOPE.md. Reuse it; do not retrain it unless a later gate needs it |
| R1: resource monitor | ROS-free core that logs CPU, GPU, RAM, temperature, process timing and battery V/I/SoC to one timestamped file; a thin ROS 2 node around it | Runs in simulation and on recorded bags; rates and units recorded; nothing touches the GPU stack configuration (D-008) |
| R2: map, localization and discovered area | Occupancy/known-area map in HERCULES; one discovered-area definition (m²) used by every stage | Known area grows only from real sensor returns; unknown never counts as free; the same definition is used in labels and in evaluation |
| R3: frontier detection and B1 explorer | Frontier clusters on the map; classical explorer (area ÷ distance) driving in HERCULES | Expands known area, skips unreachable frontiers, stops on mission/time/return conditions |
| R4: terrain-aware utility (B2, B3) | U(f) with local traversability (B2), then aerial-prior predictions of T, V, R (B3); hard risk gate | Infeasible or high-risk candidates are rejected before scoring; missing predictions fail closed |
| R5: resource terms and degraded modes (B4) | E and C terms, return-energy reserve, rules for low battery or high compute load (lower inference rate, fewer candidates, return home) | Explorer always keeps the return reserve in simulation tests; degraded-mode switches are logged with their cause |
| R6: HERCULES ablation | B0–B4 on the same maps, seeds and start poses, at several RA01 locations | Weights and thresholds frozen before test runs; results by location; failures reported |
| R7: supervised Jackal validation | Short human-approved Jackal runs of the best stage vs B1 | Simulation gates passed; human drives or approves every motion; predicted vs measured outcomes |

Order: R1 and R2 first (they can run in parallel), then R3 → R4 → R5 → R6 → R7. ML code stays ROS-free in `ml/`.
ROS 2 nodes go in `ros2_ws/` as small modular packages (`resource_monitor`, `frontier_detector`,
`resource_aware_planner`, `degraded_mode_manager`). Create a package only when its work package starts.

Report per run: discovered area, area per joule, area per CPU-second, mission time, path length, energy, minimum
clearance, peak tilt, interventions, return-home success, CPU/GPU/RAM/temperature. Keep simulated and real results
apart.

Open item for the user: the end date. `docs/plans/CLOSING_WORKPLAN_2026-10-11.md` gives 23 Oct 2026, and D-013
gives 2 Nov 2026. R6 and R7 depend on how much time is left.
