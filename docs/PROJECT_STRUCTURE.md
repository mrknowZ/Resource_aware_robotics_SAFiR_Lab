# Project structure

Read `HANDOFF.md` for the current gate and `CODEBASE_MAP.md` for the active
pipeline. This page explains where to put new work. Older output paths are
kept because manifests and reports cite them.

| Path | Purpose | New work goes here when… |
|---|---|---|
| `ml/` | Reusable, ROS-independent data, geometry, feature and model code | more than one experiment needs the logic |
| `scripts/` | Thin commands for simulation, dataset construction and evaluation | a person or `rae` needs to run a task |
| `scripts/field/` | Jackal field recording and offline analysis commands | it is specific to physical Jackal data |
| `scripts/fixtures/` | Synthetic pipeline checks | output is explicitly a fixture |
| `ros2_ws/src/` | ROS 2 packages | it publishes/subscribes ROS interfaces |
| `config/` | Versioned settings and calibration | a run needs selected input settings |
| `tools/` | Stable everyday interface (`rae`) | it wraps existing commands |
| `simulation/` | Simulator assets and integration | it configures HERCULES/Unreal |
| `setup/` | Machine/bootstrap scripts | it installs or checks dependencies |
| `literature/` | Papers and research notes | it describes external work |
| `docs/` | Guides, plans, audits, decisions and handoffs | it explains or records work |

Generated outputs have separate homes: `experiments/` for captures and
sessions, `rosbags/` for the existing field bag collection, `datasets/` for
derived datasets, `results/` for evaluations and `RESULTS.md`, and `models/`
for weights. `archive/` holds historical scratch evidence. The root
`_QUARANTINE_FABRICATED_DATA_20260917/` is a permanent, clearly labelled
record and must not be treated as valid input.

For new analyses, put reusable logic in `ml/` and a small command in
`scripts/field/` or `scripts/`. Keep paths to source captures, split rules,
calibration versions and model provenance in the output record. Do not move
historical outputs to make the directory tree appear tidier: some manifests
contain absolute paths, and moving them would break reproducibility.

This arrangement is incremental. `scripts/field/` still contains many
historical one-off analyses; its README indexes them by job. Extract a shared
helper only when changing the scripts that use it, with fixture equivalence
checks. The structural review and priorities are in
`docs/audit/STRUCTURAL_REVIEW_2026-10-13.md`.
