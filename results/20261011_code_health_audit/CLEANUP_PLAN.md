# Cleanup plan — baseline recorded before source edits

| Priority | File | Problem / risk | Fix / expected behavior change | Regression |
|---|---|---|---|---|
| P1 | scripts/field/front_camera_model.py | NaN/inf and nonpositive height accepted; schema silently falls back | Validate explicit schema, all six v1 values, numeric finite values and positive height; preserve legacy defaults | Legacy projection parity; six-axis tests; invalid configs rejected |
| P1 | scripts/field/build_paired_view_datasets.py | Reusing output can overwrite manifest and retain stale hardlinks | Preflight all three outputs before creating any; refuse existing destinations | Existing sentinel unchanged, fresh fixture identity preserved |
| P1 | scripts/field/cut_front_camera_patches.py | zip silently truncates unequal input lists | Reject unequal labels/tables/media counts before I/O | CLI invalid-input test |
| P1 | config/field/j100_0751_recording.json | 1–30 Hz metadata conflicts with 50 Hz capture | Declare 1–20 Hz for future recording audits; no old configs/labels modified | Config loader and recorder tests |
| P0 documentation | scripts/field/README.md | Claims all scripts passive despite human-only motion tool | Explicit operator-only exception; no tool execution | Source comparison |
| P2 | scripts/tests/README.md | No reliable whole offline-suite command on installed pytest | Document split safe suite and exclusions | Baseline/final commands |

Do not consolidate duplicate numerical routines: exact AST duplicates exist but different historical protocols and interfaces need dedicated review. No removals. Planner missing-layer bypass and boundary behavior remain explicit review findings; changing prototype semantics requires a separately validated planner batch. No calibration estimates, thresholds, splits, hyperparameters or numerical algorithms changed. No commits/pushes.
