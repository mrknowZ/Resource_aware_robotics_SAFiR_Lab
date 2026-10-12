# Software safety hardening — 2026-10-11

Evidence/output folder: `results/20261012_software_safety_hardening/` (user-requested folder date).

| What happened | Cause | How found | Fix | Evidence |
|---|---|---|---|---|
| Exact tip angle and missing physical layers could pass | Inclusive boundary; zero/infinite defaults | Fail-first planner fixtures | Canonical feasibility gate; abs tilt boundary; required finite physical layers by default | planner_repro.log, EXACT_TIP_REPRODUCTION.md |
| Invalid paths could reach scoring/export | Checks scattered or limited to search | Empty/OOB/collision/NaN/Inf/stall fixtures | Gate before integration, geometry, ranking and export; exact requested cells; unsafe diagnostic baseline excluded | PLANNER_SAFETY_AUDIT.md, final_focused.log |
| Unknown ground became flat; missing area or invalid geometry clearance accepted | Convenience fallback and incomplete prediction contract | Five ground/geometry failures plus missing-area failure | Raise on unknown attitude; validate geometry outputs before objective | unknown_geometry_repro.log, area_repro.log |
| Survey/transit readers treated unknown clearance as safe or repaired endpoints | NaN comparisons false; endpoint neighborhood clearing; clipped samples | Source audit and pure AST Planner fixtures, no simulator import | Unknown blocked; no endpoint clearing; sampled-line canonical validation | transit_repro.log, transit_after.log, UNKNOWN_CELL_AUDIT.md |
| Active output writers reused historical destinations | Fixed filenames and permissive mkdir/open | Writer inventory and sentinel CLI fixtures | Default refusal, explicit logged --overwrite where offered, create-only otherwise | writer_inventory.csv, OUTPUT_WRITER_AUDIT.md |
| Duplicate identities and empty folds survived | Dictionary collapse; insufficient group/target validation | Paired duplicate, malformed fold/target and block-count fixtures | Validate before mapping/fold construction/training; reject empty partitions | data_repro.log, pair_duplicate_repro.log, block_fold_repro.log |
| Unverified GNSS transform could accompany executable-style global route files | Local/global evidence conflation | Real route exporter source + registration fixtures | Only local recorded-frame outputs; global export requires global_validated; current caller always unverified | REGISTRATION_GATE.md |
| Proxy/terminal energy validity and idle bookkeeping implicit | Scalars without validity contract | Producer audit and idle-once fixture | Explicit statuses, PARTIAL field metadata, reject double idle subtraction | ENERGY_STATUS_AUDIT.md |
| Some model provenance absent from future configs | Scattered loader/config metadata | Saved protocol and monkeypatched loader fixtures | Provenance record; actual checked hash; optional offline HF revision and resolved commit | MODEL_PROVENANCE.md, MODEL_RECORDS.json |
| New helper import broke file-based pytest collection | Importlib tests do not always place script directory on sys.path | integration_main.log | Package/direct-file fallback; full suite rerun | import_recovery.log, final_verified.xml |

Validation: 406 baseline -> 455 passing, zero final failures, two unchanged skips; 49 new cases. All 88 golden hashes/checks unchanged, real-map paths cell-identical. Existing fixtures use CPU intentionally; no real training, downloads, ROS motion or simulator run. Physical safety/global registration and absolute energy remain unvalidated. No commit/push at user's explicit instruction.

Rule: preserve unknown as unknown; validate the exact requested route before scoring; never alter input data to satisfy the gate. A finite map and passing software tests are not physical navigation authorization. Reject existing scientific destinations before side effects; versioned diagnostic artifacts and generated infrastructure remain explicitly classified.

Final Git check: HEAD advanced externally during this session from 146e71fc95bbb950a184d45264e01b7d46e78ea5 to 5d1d394ab092fb73d56f9cb67060aba885c4a3f1 (paper-comparison documentation and one knowledge-base lesson only). This agent issued no commit/push and did not revert that commit. Safety-hardening changes remain uncommitted; tested code was unaffected.

## Navigation direction clarified — 2026-10-12

The user wants image-based global routes, LiDAR/camera local planning, feasible-path selection and velocity control, followed by off-road exploration. The sequence is recorded in `docs/plans/OFFROAD_NAVIGATION_SEQUENCE_2026-10-12.md`. Software feasibility tests do not establish that this integrated navigation loop exists. First demonstrate a registered map/robot pose and global route candidates offline; then local perception, simulated closed-loop control/replanning and exploration. Global map coordinates need not be geographic coordinates. Physical motion still requires separate human approval. This session changed documentation only.
