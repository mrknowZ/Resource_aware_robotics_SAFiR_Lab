# docs/status/ — status, decisions, experiment records

State-tracking documents: what is true now, what was decided, what was run. Read the newest first.

## Start here

- [`PROJECT_STATUS_2026-09-24.md`](PROJECT_STATUS_2026-09-24.md) — **the current summary**: goal, setup, what
  works, results (all null so far), why, deviations from the paper, next steps.
- [`DECISIONS.md`](DECISIONS.md) — the D-NNN decision log (for example D-012: HERCULES only, Gazebo frozen;
  D-013: parallel development).
- [`../knowledge_base/`](../knowledge_base/README.md) — every solved problem (newer than most files here).

## Contents

| File | What it is | Status |
|---|---|---|
| `PROJECT_STATUS_2026-09-24.md` | Current project status | **current** |
| `DECISIONS.md` | Decision log D-001… | current (append-only) |
| `PROBLEM_SOLUTION_LOG.md` | Presentation-oriented defect record, 2026-09-21 to 09-24 | current record; the knowledge base continues it |
| `ISSUE_RESOLUTION_20260921.md` | Issue resolution and blockers of 2026-09-21 (cited by `AGENTS.md`) | superseded in parts by 2026-09-24 status |
| `CURRENT_STATUS.md` | Evidence-based status, last changed 2026-09-21 | stale; use the 2026-09-24 status |
| `ACTIVE_ISSUES_20260921.md` | Documentation review issues, 2026-09-21 | historical |
| `EXPERIMENT_PROTOCOL.md`, `EXPERIMENT_LOG.md` | Experiment protocol and log (Phase-1 era) | historical framework |
| `M1_M3_EXECUTION.md` | M1–M3 execution record: paper verification, environment, smoke commands | historical |
| `RESEARCH_GAP.md` | Research question and candidate contribution | background |
| `HERCULES_READINESS.md`, `environment_audit.md` | Installation readiness audit; Phase-1 environment audit | historical |
| `HUSKY_CHAOS_PHYSICS_INVESTIGATION.md` | Husky physics divergence on Cesium (2026-09-18/20) | historical investigation |
| `CESIUM_CAMERA_REGISTRATION_INVESTIGATION.md` | Cesium/AirSim camera registration investigation | historical investigation |
| `GEMINI_HANDOFF_PROMPT.md` | Handoff prompt about two simulator bugs, 2026-09-20 | historical |
| `WEEK_REPORT_2026-09-14_to_2026-09-21.md` | Weekly report | historical |
| `logs/` | Images and one log written by one-off scripts (see below) | historical evidence |

### `logs/`

Output that one-off scripts wrote into the docs tree instead of `experiments/` (audit A16). Kept because
documents cite it.

| File | Written by |
|---|---|
| `cold_baseline_drone1.png`, `cold_registered_drone1.png`, `cold_diff_amplified.png` | `scripts/run_cesium_cold_test.py` |
| `husky_chaos_physics_test.log` (git-ignored) | `scripts/test_husky_physics.py` |
| `husky1_front_center_post_drive.png` | cited in `HUSKY_CHAOS_PHYSICS_INVESTIGATION.md`; writer unverified |
| `drone1_camera0_current.png`, `cam_live/` (`drone_0.png`, `drone_3.png`, `husky_front_center.png`) | camera snapshots, committed 2026-09-20 (`b632193`); writer unverified |

New outputs go to `experiments/` or `results/`, not here.

## Related

[`../README.md`](../README.md) · [`../plans/README.md`](../plans/README.md) · `results/INDEX.md` (all evaluations) ·
`experiments/INDEX.md` (all captures)
