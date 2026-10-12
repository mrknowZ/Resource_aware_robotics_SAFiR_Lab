# Findings and scope — 2026-10-11

Baseline HEAD `146e71fc95bbb950a184d45264e01b7d46e78ea5`, branch main. Entire tracked source/config inventory was triaged; this is not a claim of line-by-line verification of every historical script. `SOURCE_CLASSIFICATION.csv` has 4,695 entries (includes the just-created audit helper); classifications are directory-level candidates, with authoritative script exceptions in scripts/README.md. 285 tracked Python sources parse, 13 shell scripts pass bash -n, five config JSON files parse. No arbitrary module importing: ROS/Unreal scripts can have side effects. Safe tests supply import/integration checks for their covered modules.

## Active versus retained

- ACTIVE: scripts/field current October patch/label/evaluation tools; ml/terrain_costs, traversability, dinov2/dinov3, aerial_features, energy, trajectory and costmap; field config and passive recorder; terrain_geometry pure interfaces.
- LEGACY_BUT_REQUIRED: earlier simulator capture/evaluation paths, canonical legacy mount input, ROS bringup/watchdog (offline review only), earlier LiDAR feature builder. Preserve old schemas and algorithms for referenced results.
- HISTORICAL: experiments, earlier result runners, docs/archive, frozen Gazebo. scripts/README.md explicitly labels drone_lane/process_drone_video as superseded; their fixture tests remain useful. This overrides directory-level ACTIVE triage.
- EXPERIMENTAL: remaining HERCULES tools, planner prototypes, exploratory registration/depth/energy scripts. No evidence of physical readiness follows from their existence.
- GENERATED: result/config payloads and Graphify; datasets and models mostly Git-ignored.
- UNKNOWN: inventory paths without confirmed lifecycle. Keep. No SAFE_TO_REMOVE candidate was established, so no source was removed. Duplicate-body analysis alone is not a deletion justification; no dead-code claim is made without calls/docs/history evidence.

## Fixed findings (not proven recent regressions)

1. **Calibration validation (P1):** load_calib accepted NaN/infinity, bool values and nonpositive height; v1 omitted lateral/yaw silently defaulted. Source inspection plus 8 failing validation cases exposed this. Explicit schemas now require all six finite values and positive height, unknown schema rejected. Flat legacy input retains the old defaults. Legacy rotation/centre parity is exact. No measured value invented.
2. **Evidence overwrite (P1):** paired builder used exist_ok=True and rewrote dataset.json while retaining existing hardlinks. Preflight now rejects any existing one of three destinations before reading input or creating another directory. Three sentinel tests and a fresh explicitly synthetic pairing test pass. This is not a transaction against concurrent competing writers; use unique output prefixes.
3. **Silent input truncation (P1):** front cutter zipped labels/tables/media without comparing lengths. Unequal lists now fail before calibration or data I/O. Equal-list projection code is unchanged.
4. **Recording metadata (P1):** recording config declared 1–30 Hz although real labels explicitly use 1–20 Hz and sensor is ~50 Hz. New recording config now declares 1–20 Hz. Historical configs and label tables untouched. Existing 30 Hz negative test initially failed because it implicitly read the default: made the unsupported band explicit and added a supported-band/non-research-ready check. Failed intermediate log retained.
5. **Misleading safety documentation (P0 docs):** field README claimed every script passive. lane_drive_operator publishes Twist after GO. README now makes its human-only exception explicit. Never executed/imported that tool here.
6. **Test harness (P2 docs):** default combined collection collides on DINO module names; pytest 6.2.5 importlib mode cannot handle two package __init__ files. Documented a split invocation, no environment changes. Initial failures retained. All affected tests subsequently pass.

## Remaining important debt (ten items)

1. **Planner safety incomplete:** multiobjective._require_safety_layers only requires tilt for lam2, not the default hard tilt constraint. Missing clearance/tilt can still produce a path and finite objective; score carries unknown flags. `<= hard_tilt_fraction` admits exactly the tip angle despite the comment. `planner_safety_findings.json`: 4/4 fixture cells pass for each case. Prototype behavior predates this cleanup; changing the historical API needs explicit safety-mode design and planner regression coverage. No real deployment certificate.
2. **Overwrite protection incomplete:** build_trajectory_labels, cut_front_camera_patches, lidar_patch_features, decode_velodyne_scans and exploratory report writers retain reusable output behavior. Do not rerun into historical folders. Guarding the paired builder does not solve every writer.
3. **Label API boundary:** canonical compute_mz default remains 1–30 Hz and does not reject above-Nyquist requests. Real field callers explicitly pass 1–20 Hz. Preserve old sim protocol; add caller-aware validation/versioning before broad reuse.
4. **Spatial independence:** saved block keys are disjoint; that does not prove spatially disjoint footprints across adjacent blocks or cross-session physical locations. Known overlapping-patch protocol P and same-site cross-day tests remain limited. No new independent-site claim.
5. **Model/statistics reproducibility:** DINOv3 adapter resolves a model ID without requiring a revision; paper runner records resolved hf_commit but adapter-wide locking is incomplete. bootstrap_eval.spearman uses ordinal argsort ranks, not average tied ranks; do not silently change historical rho. RMSE/MAE are independently reproduced.
6. **Calibration/pair provenance:** no physically measured mount; derived depth calibration is distinct. Pair builder source_image_sha256 hashes frame identity text rather than file bytes; patch_sha256 does hash actual bytes. Avoid interpreting it as source-content integrity. Full 9,176-view recut was not repeated.
7. **LiDAR boundaries:** two feature builders intentionally implement different historical definitions; keep both. Decoder calibration assumes VLP16 corrections; ROS official-node comparison was not rerun. Active look-ahead enforces scan time < patch start, but pose interpolation gaps, frame/tilt validity and packet edge cases need broader tests.
8. **Energy and registration:** absolute battery scale unresolved; E_motor_J is a proxy. 26.19 m GNSS RMS in replayed r1 map makes WGS84 routes unsuitable for navigation. Real costmap route files still contain WGS84 coordinates; they are not execution authorization. Route-sheet Mz percentile/edge gate is not a physical clearance/tip-over model.
9. **Fragile tooling:** 270 static indicators include host paths, large functions, broad exceptions; see STATIC_FINDINGS.csv. convert_velodyne_packets.sh lacks guaranteed child cleanup trap and assumes a chosen ROS domain is isolated; not executed. No generalized style churn or exception deletion.
10. **Environment/coverage:** NVML mismatch, 33 GB free/99% disk, unpinned multi-environment test dependencies and no hardware/CUDA inference performance baseline. No colcon/live lifecycle runs because this task disallows robot-control execution and no ROS source changed. Offline geometry passed; no whole-stack deployment claim.

## Research red flags (all 18 requested checks)

| # | Check | Finding and evidence |
|---|---|---|
| 1 | Inconsistent Mz formulas | Active field builders call ml/terrain_costs/labels.compute_mz; PSD → band integral → log1p. Different bands/smoothing explicitly retained for historical protocols. |
| 2 | 1–30 Hz at 50 Hz | Recording metadata fixed; field builder defaults already 1–20. Canonical API can still accept an invalid band (debt 3). |
| 3 | Band power called Mz | Actual golden raw label reproduces log1p power; no such mislabel found in inspected active path. |
| 4 | Windows treated as runs | Saved evaluation groups are spatial block run_ids, not 0.3 m sample windows; physical independence remains limited. |
| 5 | Spatial leakage | Fold group sets disjoint; exact footprint/buffer separation not certified. Protocol P historical leakage explicitly documented in KB. |
| 6 | Test tuning | paper_protocol_cv uses ytr for constant/min/max and train features for mean/std, validation for epoch selection. Cannot certify historical human decisions solely from source. |
| 7 | Pair drift | 885 IDs, labels and group/split fields agree, legacy pose algebra exact; full recut/physical alignment not certified. |
| 8 | Sim as real | Golden manifests explicitly domain real; new tests explicitly synthetic fixture. No simulation result promoted. |
| 9 | Future LiDAR | Active lidar_patch_features requires st < patch t_start; one real patch reproduced (16 scans, 5,657 points). |
| 10 | Proxy energy | E_motor_J retained as proxy; no absolute-energy claim. |
| 11 | Unknown terrain safe | NaN vibration is blocked; missing safety layer bypass remains in multiobjective (debt 1). |
| 12 | Bad GNSS navigation | Exported coordinates retained, not executed; RMS 26.19 m explicitly unsuitable. |
| 13 | DINO superiority | No new claim; nine saved model/seed RMSE/MAE values recomputed, not a superiority test. |
| 14 | UAV CI spans zero | Existing TABLE1/KB retain inconclusive advantage; no claim upgrade. Full CI rerun not performed. |
| 15 | Utility = safety | Explicitly rejected: unknown flags can coexist with finite J; planner replay proves reproducibility only. |
| 16 | Failed runs excluded | _OOM_FAILED_20261010 and historical failed reports preserved; audit failed tests retained. Exhaustive attrition accounting remains outside verified results. |
| 17 | Unversioned overwrite | Paired-builder guard fixed; other writers listed as debt. Existing references hashed before/after. |
| 18 | Hidden calibration | Shared six-value loader/config checked; nominal LiDAR transform remains source-documented and unmeasured. |

## Duplication / dead-code disposition

DUPLICATES.json records exact AST-body matches: hash helpers, DINO datasets/heads, eval_clean_retrain/eval_prior_map bootstrap helpers, test fixtures and Unreal utilities. Numerical/bootstrap consolidation could alter past protocols or dependency availability; HISTORICAL_KEEP or UNKNOWN_KEEP. Searched callers via Graphify/source and relevant script inventory/history; none established safe for deletion. No historical research scripts, invalid evidence or experiment data deleted by this review. Graphify regeneration replaces its derived wiki/community files; these are generated navigation artifacts, not experiment evidence.
