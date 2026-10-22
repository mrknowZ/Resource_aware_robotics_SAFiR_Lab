# docs/plans/ — plans and scope

Forward-looking documents: what the project is trying to do and how each piece of work was planned.
A plan says what was intended; whether it happened is recorded in `docs/status/`, `results/` and the
knowledge base. Current overall state: [`../status/CURRENT_STATUS.md`](../status/CURRENT_STATUS.md). Inputs and outputs:
[`../field/PAPER_INPUTS_OUTPUTS.md`](../field/PAPER_INPUTS_OUTPUTS.md) (D-018). Dated plans keep their original wording
(for example "bumpiness" as a traversability output); where they differ, D-018 wins.

## Contents

| File | What it is | Status (as of 2026-10-21) |
|---|---|---|
| `RESEARCH_SCOPE.md` | Authoritative scope: *Resource-Aware Off-Road Robotic Exploration Using Aerial Traversability Priors* (D-017, D-018); the paper/DINO work is the aerial-prior component | **current** (named in `AGENTS.md`) |
| `PROJECT_PLAN.md` | Work packages R0–R7 and the staged baselines B0–B4 | **current** |
| `PHASES.md` | Milestone status R0–R7 and the mapping to the original phases (Phase 1 not marked passed) | **current** |
| `OFFROAD_NAVIGATION_SEQUENCE_2026-10-12.md` | Global (aerial) and local (LiDAR/camera) navigation sequence; its steps feed R2–R5 | current |
| `reimpl_uav_terrain_awareness_PLAN.md` | Paper reproduction and DINO implementation plan (2026-09-14) | historical (workstream finished; D-017) |
| `CESIUM_10RUN_TEST_PLAN.md` | The 2026-09-24 Cesium 10-run test, including the **capture gates** used by `run_route_session.py` and `check_capture.py` | done (null result, `results/20260924_cesium10_eval/`) |
| `TESTING_PLAN_ROUND2.md` | Round 2 after the null round 1 | done (null result, `results/20260924_round2_eval_by_run/`, `_by_area/`) |
| `UE54_UPGRADE_PLAN.md` | Port HERCULES to UE 5.4 to use the Fab plugin | Phases 1–3 checked (`results/20260924_ue54_verification/`); Fab works |
| `REPO_ORGANIZATION_PLAN_2026-09-25.md` | Organise, document and clean the repository; the `rae` toolkit | historical (done; `docs/STRUCTURE.md`) |
| `HERCULES_PILOT_PLAN.md` | Synchronised UAV–UGV capture pilot in HERCULES (2026-09-10) | historical |
| `CESIUM_SETUP_PLAN.md` | Cesium for Unreal on Linux, step plan (Steps 3–4 used `simulation/hercules/cesium/`) | historical (Cesium is working) |
| `JACKAL_OUTDOOR_SESSION1_PLAN_2026-09-26.md` | First outdoor Jackal session: go/no-go checks, lanes and passes, recording call sheet, success criteria, output folders | done 2026-09-26 (asphalt only, no drone; `results/20260926_jackal_outdoor_s1/`) |
| `JACKAL_OUTDOOR_SESSION2_PROTOCOL_2026-10-01.md` | Second session: paired drone + Jackal capture on 2–3 surfaces; paper (Warthog) vs Jackal adaptations, pre-session fixes, lanes crossing surface boundaries, hover plan, stop–go sync pattern, success criteria C1–C6, processing to build | historical (sessions 2 and 3 were run on 2026-10-04 and 2026-10-07) |
| `SIM_READINGS_EXPLORER_PLAN_2026-10-14.md` | **Plan to 23 Oct:** sim readings with modelled Husky A200 battery → predictor f → resource-aware explorer (B1 vs B4) → report (run on Lake_Showcase) | **current** (approved 2026-10-14) |
| `TRAJECTORY_OUTCOME_PLAN_2026-10-01.md` | The per-frontier predictor (R0) — predict what a trajectory will cost from the drone view + reference trajectory (x, ẋ): time, energy, discovered area, traversability (IMU, ΔV), risk (closest obstacle, tip-over); per-segment prediction, 7 gated steps | historical basis; the I/O list is now D-018 in `../field/PAPER_INPUTS_OUTPUTS.md` |
| `JACKAL_SENSOR_FIX_PLAN.md` | Jackal stationary sensor diagnosis | historical / open field item |
| `SCOPE_ALIGNMENT_20260914.md` | Record of the 2026-09-14 scope change | historical record |

"Historical" plans may contain paths that have since moved. The open work is listed in `PROJECT_PLAN.md` (State) and
in the open gaps of `../field/PAPER_INPUTS_OUTPUTS.md`.

## Related

[`../README.md`](../README.md) · [`../CODEBASE_MAP.md`](../CODEBASE_MAP.md) · [`../knowledge_base/`](../knowledge_base/README.md) ·
[`../status/DECISIONS.md`](../status/DECISIONS.md)
