# Milestones and original phase gates

Active milestones follow [PROJECT_PLAN.md](PROJECT_PLAN.md) (resource-aware exploration, D-017, 2026-10-13; I/O contract D-018).
The paper-reproduction milestones M1–M6 of 2026-09-14 are in git at `c4a692e0`. Their evidence stays in
`results/` and in `../SAFIR_MASTER_EXECUTION_PLAN.md`.

| Milestone | Status (2026-10-21, simulation) | Completion evidence |
| --- | --- | --- |
| R0: aerial prior and outcome predictor | Exists with limits | Sim reproduction; real models ≈ surface type; per-segment predictor: energy (modelled) and vibration from height map + speed, no signal for area/Δv/d_min/tip-over (`results/20261020_predictor_dem/`) |
| R1: resource monitor | Partial | `scripts/monitoring/resource_logger.py` and tests; no ROS 2 node, no recorded-bag run |
| R2: map and discovered area | Partial | LiDAR map while driving = LiDAR area label, 16/16 (`results/20261019_live_map/`); ray cast over-counts by ≈ 46 % |
| R3: frontier detection + B1 | Partial | B1 runs offline and in sim (`results/20261015_explorer/`) |
| R4: terrain-aware utility (B2, B3) | Partial | B3 runs with the aerial risk gate; B2 missing |
| R5: resource terms + degraded modes (B4) | Partial | Return reserve kept 16/16; online correction (`results/20261016_online_learning/`); degraded modes missing |
| R6: HERCULES ablation B0–B4 | Not started (offline missions only) | Frozen protocol, several locations, results vs B1 |
| R7: supervised Jackal validation | Not started | Human-approved runs, predicted vs measured outcomes |

These milestones do not mark the original phases passed. Original Phase 1 stays unpassed: Gazebo P1-A passed;
P1-B's action succeeded, but its safety gate failed. Gazebo is frozen (D-012).

The original phase list in [`../archive/pre_dino_alignment_20260914/PHASES.md`](../archive/pre_dino_alignment_20260914/PHASES.md)
maps to the milestones as follows:
- Phase 2 (local traversability) → R4/B2.
- Phases 3–5 (aerial features, global traversability, energy) → R0 and R5.
- Phase 6 (resource-aware frontier exploration) → R3–R5.
- Phase 7 (HERCULES large-scale) → R6.
- Phase 8 (integrated validation) → R7.

The mandatory validation order still applies before any real-robot step: simulation, then stationary real, then
human-approved controlled motion.
