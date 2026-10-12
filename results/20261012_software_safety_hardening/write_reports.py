"""Write this session's audit documents only; no scientific data mutation."""
from pathlib import Path
import json,csv,hashlib,subprocess,xml.etree.ElementTree as ET
O=Path(__file__).parent

def put(name,text): (O/name).write_text(text.strip()+'\n')
put('PLANNER_SAFETY_AUDIT.md', '''# Planner feasibility audit — PASS (software boundary)

What happened: scoring accepted empty/invalid routes, default missing physical layers, and an exact tip boundary. A separate simulation transit planner actively cleared obstacles around its endpoints.
Cause: safety was partly represented by soft objective penalties, permissive defaults and endpoint repair.
Found by source tracing and failing fixtures: planner_repro.log, unknown_geometry_repro.log, area_repro.log, sampled_line_repro.log, transit_repro.log.
Fixed in ml/costmap/feasibility.py: canonical validate_path_feasibility returns is_feasible, reasons, warnings, minimum clearance, maximum slope/tilt, unknown/invalid fractions, NaN/Inf, bounds, registration and stall flags. require_feasible raises InfeasiblePath carrying that record. Sampled survey polylines check intervening cells through the same gate.

Call sites: multiobjective plan/candidate_paths/score_path/rerank; costmap.dijkstra/path_profile; plan_drive_paths; real_costmap_routes; route_sheet; search_routes; plan_routes_from_topview; run_route_session.Planner. build_costmap uses dijkstra/path_profile. Unsafe diagnostic straight baselines are recorded as rejected and excluded from waypoint exports. Simulation transit no longer clears endpoint neighborhoods.

Gate ordering: grid path checks run before path integration/geometry scoring and before export. Geometry-produced area and optional minimum clearance are validated before objective/ranking. A nonzero area weight requires its predictor. Required map layers must exist and be finite. Zero/negative speed_ratio rejects predicted stall. Requested start/goal cells must be reached exactly; out-of-bounds coordinates are never relocated to a free cell. Grid discretization still represents coordinates by their containing cell; this is not continuous swept-volume collision certification.

Existing configured limits and objective formulas are unchanged. Slope/tilt/clearance limits without evidence are explicitly inactive in generic offline checks; multiobjective defaults require physical clearance and tilt. One cross-day offline comparison explicitly records research_fallback because those layers do not exist. All field/survey route exports remain unauthorized for navigation.

Evidence: final_verified.xml (321 passed), final_focused.log (90 passed), planner_final.log (saved real-map routes cell-identical). No simulator, ROS publisher or physical robot/UAV command was run. No physical tip angle, footprint or global safety certification is established.''')
put('EXACT_TIP_REPRODUCTION.md', '''# Exact tip and missing-layer reproduction — PASS

Before: cell_cost used tilt_fraction <= hard_tilt_fraction. With the existing placeholder theta_tip_deg=30 and hard_tilt_fraction=1, a cell at exactly 30 degrees was passable. Default absent clearance/tilt became infinity/zero, permitting ranking without physical evidence.
After: absolute tilt at or beyond the configured boundary is rejected; supplied NaN/Inf clearance/tilt is rejected. The configured numeric limits were not changed. Default missing physical layers raise an error. An explicit reason-bearing offline research fallback may omit unavailable layers but cannot excuse invalid values, collisions or a failed exact endpoint.

Tests: ml/costmap/test_feasibility.py::test_exact_tip_angle_rejected and test_missing_default_safety_layers_rejected. planner_repro.log records 17 failures/1 pass before repair; gate_after.log records 18 passing. Existing algorithm fixtures now explicitly supply synthetic finite clearance/zero tilt; that data is confined to tests and labelled fixture. Real data was never filled to make a test pass.

Additional endpoint defect: run_route_session.Planner cleared a 7x7 neighborhood at both ends. transit_repro.log demonstrates unsafe endpoint acceptance and unknown-cell acceptance. transit_after.log demonstrates rejection. The search algorithm itself was retained.''')
put('UNKNOWN_CELL_AUDIT.md', '''# Unknown-cell audit — PASS (audited active readers)

- ml/costmap/costmap.py: finite nonnegative costs, contiguous path, valid bounds/resolution; unknown cells stay impassable.
- ml/costmap/multiobjective.py: no implicit missing physical evidence; supplied layers finite; abs tilt boundary; stalled speed rejected. Missing area predictor with active area weight rejected.
- ml/trajectory/geometry.py: unknown sampled surface remains NaN. ground_attitude no longer returns flat (0,0) for outside-map or fewer than six known ground cells; it raises. The existing explicit flat-attitude diagnostic mode remains labelled by its attitude field. No measured-label formulas changed.
- scripts/plan_multiobjective.py: removed replacement of unknown tilt with zero. plan_drive_paths preserves prediction/seen/obstacle masks and excludes infeasible baselines from waypoint exports.
- scripts/field/real_costmap_routes.py and route_sheet.py: removed nearest-valid endpoint relocation. Exact requested cells must pass; exports explicitly remain local/offline. Finite roughness is not proof of physical safety.
- scripts/plan_routes_from_topview.py: unknown/outside depth projections become blocked, with NaN clearance; clipped sampling is never sufficient to mark an outside route valid. Robot and drone traces go through the canonical sampled-line validator.
- scripts/search_routes.py: height/clearance known masks plus canonical intervening-cell validation before clearance ranking. Outputs carry feasibility and navigation_authorized=false.
- scripts/run_route_session.py: nonfinite clearance blocked; endpoint clearing removed; canonical gate before path shortening. Tests load its pure Planner AST, never the simulator client.
- scripts/build_costmap.py: uses the checked Dijkstra/profile functions. Grid.cell_of rejects OOB; nonfinite conversions fail rather than clamp. Legacy telemetry_dashboard is a documented CODEBASE_MAP trap, not an active planner.

Evidence: unknown_geometry_repro.log (5 failing boundary cases), area_repro.log, sampled_line_repro.log, transit_repro.log; final_focused.log (90 passing). The explicit cross-day fallback is in planner_eval_cross_day.py and is recorded as offline/non-navigation. No hidden fallback enables global navigation.''')
rows=list(csv.DictReader((O/'writer_inventory.csv').open()))
counts={k:sum(r['classification']==k for r in rows) for k in ('PROTECTED','VERSIONED','OVERWRITE_PRONE','HISTORICAL_ONLY')}
put('OUTPUT_WRITER_AUDIT.md', f'''# Output writer audit — PASS for active scientific CLI destinations

Inventory: writer_inventory.csv contains {len(rows)} writer-bearing scripts/modules, classifications, source writer lines and catalog evidence. Counts: {json.dumps(counts)}. Search covered open/write_text/write_bytes, json/yaml, pandas, NumPy, torch, cv2/PIL/matplotlib and copy calls in root/field scripts and active ML modules. Test-only output writers are excluded. Supporting writes are assessed under their CLI/owning output contract, not as arbitrary direct calls to internal functions.

Before: numerous field builders/extractors and fixed reports opened existing outputs for replacement. writer_repro.log reproduces silent reuse. After: scripts/field/output_safety.py checks every declared destination before input processing/writing. Existing files, directories and symlinks are refused. Where offered, --overwrite explicitly logs authorization; it never deletes a directory. Create-only existing pipelines remain create-only. Multi-stage tools guard their owned files/subdirectories rather than unrelated input parents. Subparser-based commands take the global --overwrite option before the subcommand.

Covered: field data/pair/fusion/label/feature builders, extraction/registration/camera reports, route files, model/evaluation/report writers, simulation logger outputs and capture destination collisions. guarded_writers.json and extra_guarded_writers.json record bulk additions; writer_inventory.csv is the final broader inventory. Historical result files were not edited. Human-operated lane logs and capture-specific diagnostics remain versioned. Two-index/graph regeneration and simulator runtime log are the only OVERWRITE_PRONE entries; they are infrastructure, not scientific results. Legacy scripts remain labelled HISTORICAL_ONLY, never silently promoted.

Evidence: tests preserve sentinel files, reject existing destinations before missing inputs are read, and exercise explicit overwrite on a fixture fold writer. final_focused.log and final_verified.xml. Static AST checks cover the full changed source set; hardware/simulator writers were not launched. Preflight protection assumes one writer per destination; it is not a cross-process locking system.''')
put('SPLIT_BOUNDARY_AUDIT.md', '''# Split and data boundary audit — PASS

What happened: same-split duplicate IDs could collapse into dictionary entries, and malformed folds/targets could reach later pipeline steps. The block-fold writer could emit an empty test fold when k exceeded site count.
Cause: overlap checks alone did not establish unique sample identity, required metadata or nonempty partitions.
Fix: ml/data_readiness/boundaries.py validates unique/nonempty patch IDs, required run/site/group keys, finite selected targets and nonempty disjoint train/val/test groups. paper_protocol_cv uses it before constructing folds or loading merged sample dictionaries; pipeline.validate_splits and standalone regressors reject invalid samples. Paired/fused field builders reject duplicates before mapping and require aligned identities/labels/group fields. make_block_folds now rejects invalid k and missing/duplicate sample keys before writing.

Tests cover duplicates within a split, each pairwise train/val/test overlap, null/nonfinite/missing labels, missing group/ID, duplicate groups and empty partitions. data_repro.log, pair_duplicate_repro.log and block_fold_repro.log retain the failures; final_verified.xml/final_focused.log show the fixes.

No split assignments, group names, label definitions, seeds or thresholds changed for valid inputs. Duplicate groups within a partition are errors; test groups may legitimately recur across separately specified evaluation folds. These software checks do not establish spatial independence. Existing cross-day/same-site results remain cross-day/same-site.''')
put('REGISTRATION_GATE.md', '''# Registration export gate — PASS; global registration remains UNVERIFIED

Supported statuses: local_verified, global_unverified, global_validated. Only global_validated may pass require_global_registration; route_record has no research override. Invalid WGS84 ranges and nonfinite coordinates are rejected.

Current real_costmap_routes always treats global registration as global_unverified. --export-global fails before model work; there is no command-line status override. Default routes contain local recorded-odometry waypoints only, local_verified plus global_unverified metadata, feasibility and navigation_authorized=false. Route sheets likewise remain relative/local diagnostics. The old GNSS fit remains a diagnostic, not a route-export permission; the saved example has 26.19 m RMS.

Evidence: ml/costmap/test_feasibility.py global-status/exact-endpoint fixtures; source real_costmap_routes.py. No navigation controller was enabled, no physical motion was issued, and no independently validated global registration was invented. A generic validated-status API requires external evidence; current production field caller cannot supply it.''')
put('ENERGY_STATUS_AUDIT.md', '''# Energy status boundary — PASS; scientific energy readiness PARTIAL

ml/energy/status.py defines validated_measurement, terminal_VI_estimate, motor_proxy, unavailable. Records require finite joules for available energy; validated_measurement requires evidence. Unavailable has no numeric measurement. This schema labels validity; it cannot independently verify a caller's evidence.

Current field E_batt_J = terminal_VI_estimate; E_batt_drive_J = terminal_VI_estimate with idle_subtracted=true; E_motor_J = motor_proxy, not validated battery energy. Metadata explicitly sets overall_status=PARTIAL and absolute_scale_validated=false. build_trajectory_labels emits this metadata and uses subtract_idle for E_batt_drive_J. subtract_idle preserves E - P_idle*t exactly and rejects a second subtraction; it does not rescale or clamp negative driving-energy estimates. Route sheets label motor energy as a proxy in joules. The multiobjective uniform energy stand-in retains its explicit PLACEHOLDER source label; it is not a measured battery result.

Evidence: test_energy_status_and_idle_once; final_labels.xml (42 existing energy/terrain-label tests); golden raw-label checks unchanged. No current scale, efficiency, idle power, energy model or scientific target was calibrated or altered. Absolute energy remains PARTIAL, requiring independent measurement evidence.''')
put('MODEL_PROVENANCE.md', '''# Model provenance — PASS for recorded software provenance

MODEL_RECORDS.json records the locally saved real paired-drone protocol for ResNet18, DINOv2 and DINOv3: exact variant, source/checkpoint identifier, available hash/revision, preprocessing, input size, embedding and head. It cites the original protocol rather than modifying historical files.

ResNet18: torchvision ImageNet-1K local checkpoint; 512 -> 256 -> 64 -> 1, ReLU hidden/sigmoid output, 256 pixels. DINOv2: dinov2_vits14, repo commit 7764ea0f912e53c92e82eb78a2a1631e92725fc8, 384-dimensional mean patch tokens, same regression head, 224 pixels. DINOv3: facebook/dinov3-vits16-pretrain-lvd1689m, saved HF commit 114c1379950215c8b35dfcd4e90a5c251dde0d32, 384-dimensional mean patch tokens, 224 pixels. Pixel preprocessing is recorded verbatim from protocol: stored patch, optional vertical blur, antialiased bilinear resize, ImageNet mean/std. DINO features are train-standardized by the protocol.

Future standalone training configs include model_record metadata; DINOv2 records the actual checked local weight hash. DINOv3 load_backbone accepts optional revision and defaults local_files_only=true, records requested/resolved revision. paper_protocol_cv exposes --dinov3-revision; no default scientific model substitution. Missing historical fields remain unrecorded/None instead of inferred. Standalone DINOv3 captures the loaded model's resolved revision in its config.

Evidence: provenance_repro.log (4 initial failures), provenance_after.log, final_focused.log. Loader test is monkeypatched and offline. No backbone redownload, real training or changed head/preprocessing occurred. Existing tests do run tiny explicitly labelled fixture heads; those are software tests, not research results. Audit reads metadata; it does not rehash every large checkpoint or prove all old runs pinned their models.''')
put('REGRESSION_RESULTS.md', '''# Regression results

Baseline at continuation: 406 passed, 0 failed, 2 skipped (before_main.xml:272; before_labels.xml:42; before_extra.xml:92+2). HEAD 146e71fc95bbb950a184d45264e01b7d46e78ea5, main; prior audit already uncommitted.
Final: 455 passed, 0 failed, 2 skipped (final_verified.xml:321; final_labels.xml:42; final_extra.xml:92+2). 49 new test cases. final_focused.log:90 pass. Three warnings report unavailable xFormers; no silent CUDA/CPU scientific-job fallback occurred. Existing offline test fixtures intentionally use CPU; no heavy training job was started.

Fail-first records: planner_repro, data_repro, writer_repro, pair_duplicate_repro, provenance_repro, unknown_geometry_repro, area_repro, sampled_line_repro, transit_repro, block_fold_repro. integration_main.log records a collection error from direct file-based helper imports; import fallback fixed it (import_recovery.log and subsequent full suites). unknown_geometry_after.log records an incorrect test-path invocation; corrected in unknown_geometry_after2.log. Failed logs were preserved rather than erased.

Golden before versus final: all 88 reference hashes and checks equal.
- Mz: recomputed raw 0.20758533925745615 vs rounded saved 0.20759, within original 1e-5 tolerance; 1,427-label SD 0.18432511854071076.
- 885 real paired IDs/labels/run/site/split records unchanged; identity hash 27fdb9ad2e911538f7a42c9f7b01103ace8f99d45e81f1e72daa0293667dfbb0.
- Camera pose algebra identical; no full image recut performed.
- One real LiDAR patch: 5,657 points, 16 scans; feature maximum difference from saved precision 5.11e-15, identical before/after.
- Three models x three seeds: saved predictions reproduce the same RMSE/MAE; constant RMSE 0.230615537818083. No rerun of inference/training.
- Real saved 918x466 map: shortest 173.90 m/545 cells and least-cost 176.83 m/565 cells, path hashes identical to HEAD. Replay helper uses the historical saved endpoint-selection convention solely for algorithm parity; active CLI now refuses unsafe requested endpoints. This replay does not certify new physical route safety.

Evidence: golden_before.json, golden_final.json, planner_final.log, planner_replay.json. Bounded NumPy/CSV checks have no GPU implementation; no full-corpus/data regeneration. ROS motion/lifecycle/hardware integration and simulator execution remain untested in this session.''')
put('REPORT.md', '''# SAFiR SOFTWARE SAFETY HARDENING REPORT

Output folder: results/20261012_software_safety_hardening/. Starting state: main at 146e71fc95bbb950a184d45264e01b7d46e78ea5, with the previous code-health audit already uncommitted. No commit or push performed (explicit user instruction). The client date is 2026-10-11 America/Toronto; the folder date follows the user's request.

| Boundary | Result |
|---|---|
| Planner feasibility before scoring/export | PASS: canonical structured gate integrated |
| Exact tip / missing physical layers | PASS: reject by default |
| Unknown/invalid cells | PASS in audited active readers; no physical certification |
| Active scientific output protection | PASS: refuse existing destination or existing versioned contract |
| Split/data safety | PASS: identities, targets, required keys, partitions |
| Global route export | PASS: current unverified registration blocked |
| Energy status | PASS software boundary; research energy remains PARTIAL |
| Model provenance | PASS recorded metadata and optional offline revision |

Tests: 406 -> 455 passed, zero final failures, two skips unchanged; 49 new cases. Selected golden outputs unchanged (Mz, 885 paired identities, camera algebra, LiDAR patch, all nine saved model/seed metrics, two real-map routes); 88 hashes unchanged. See REGRESSION_RESULTS.md.

Scientific behavior changes: NONE for valid existing scientific inputs and saved results. No label band, filter, calibration, model architecture, head, loss, split assignment, threshold value, energy scale or objective weighting changed. Safety/error semantics intentionally change: exact/negative tip boundaries reject; missing/nonfinite physical layers reject; empty/OOB/disconnected/stalled/invalid-cost paths reject; missing required area or invalid geometry clearance rejects; unknown ground is not flat; unsafe endpoints are not snapped or cleared; global export is blocked; unsafe straight baselines are excluded from executable-style outputs; outputs require explicit replacement; malformed identities/targets/folds reject; idle energy cannot be subtracted twice; DINOv3 loading defaults offline and can record a revision. Valid grid search and label computations remain unchanged in checked cases.

Remaining blockers (research/environment, not test failures):
1. Independent global registration and physical tip/clearance/footprint validation remain unavailable; no physical route authorization.
2. Absolute battery-energy scale remains PARTIAL; motor proxy is not validated battery energy.
3. Physical camera-mount measurements and independent-site evidence remain incomplete; cross-day is not cross-site.
4. Existing NVML driver/library mismatch and tight disk capacity remain untouched.
5. Hardware/live ROS/simulator integration and full image/model reprocessing were deliberately not run.

Recommendation: SAFE TO CONTINUE RESEARCH within the existing offline scope, with these boundaries and blockers retained. This does not authorize field motion, claim model superiority or validate unavailable measurements.

Next single milestone: close the existing-data research report with claims bounded by the verified evidence and remaining measurement limitations.

Detailed evidence: PLANNER_SAFETY_AUDIT.md, EXACT_TIP_REPRODUCTION.md, UNKNOWN_CELL_AUDIT.md, OUTPUT_WRITER_AUDIT.md, SPLIT_BOUNDARY_AUDIT.md, REGISTRATION_GATE.md, ENERGY_STATUS_AUDIT.md, MODEL_PROVENANCE.md, REGRESSION_RESULTS.md, FILES_CHANGED.md. No user data, weights, historical result values or prior audit outputs were intentionally changed.''')
put('README.md','''# Software safety hardening output

Entry point: REPORT.md. This folder contains audit evidence, reproduction logs, golden checks, writer inventory, model-provenance sidecar and pytest fixture outputs. tmp_* contents are explicitly synthetic test artifacts, never research measurements. All task artifacts are contained here; original recordings, datasets, models and historical result files remain in their existing locations. STARTING_STATE.md/starting.patch/starting_hashes.json preserve the pre-edit state. Failed logs are retained.''')
