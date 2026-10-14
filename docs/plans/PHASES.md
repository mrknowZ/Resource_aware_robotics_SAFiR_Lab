# Milestones and original phase gates

Active milestones follow [PROJECT_PLAN.md](PROJECT_PLAN.md) (resource-aware exploration, D-017, 2026-10-13).
The paper-reproduction milestones M1–M6 of 2026-09-14 are in git at `c4a692e0`. Their evidence stays in
`results/` and in `../SAFIR_MASTER_EXECUTION_PLAN.md`.

| Milestone | Status (2026-10-13) | Completion evidence |
| --- | --- | --- |
| R0: aerial prior and outcome predictor | Exists with limits | Sim reproduction; real models ≈ surface type; time/stall/area outcome gates failed in sim |
| R1: resource monitor | Not started | Timestamped CPU/GPU/RAM/temperature/battery log from a sim run and a recorded bag |
| R2: map and discovered area | Not started (survey-based area metric exists) | One discovered-area definition, checked against sensor returns in HERCULES |
| R3: frontier detection + B1 | Not started | B1 explores a HERCULES area and stops correctly |
| R4: terrain-aware utility (B2, B3) | Software parts exist (`ml/costmap/`) | B2/B3 runs with hard risk gate, fail-closed checks |
| R5: resource terms + degraded modes (B4) | Not started | Return reserve kept; degraded-mode switches logged |
| R6: HERCULES ablation B0–B4 | Not started | Frozen protocol, several locations, results vs B1 |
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
