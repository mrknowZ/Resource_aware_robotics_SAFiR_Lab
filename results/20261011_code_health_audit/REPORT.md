# SAFiR CODE HEALTH REPORT

## 1. Repository state

- Branch: `main`; HEAD: `146e71fc95bbb950a184d45264e01b7d46e78ea5`.
- Tracked changes before: 0; untracked Git status entries before: 0; origin divergence: 0/0; nearest tag: `power-validation-videos-20261006`.
- Ignored evidence: 1,131,544 paths under datasets/experiments/results/models at inventory time (includes small audit-generated fixture files). Git-clean did not mean data-free. Nothing cleaned/deleted/staged/committed/pushed.
- Tests available: 392 selected offline tests before, 408 after; ROS publisher/lifecycle suites excluded deliberately. See STARTING_STATE.md, TEST_BASELINE.md.

## 2. Regression status

**Overall: PARTIAL.** Selected scientific outputs preserved; no new unexplained test failures. Findings are confirmed current defects/risks, not all proven regressions from a previously validated revision.

Found/fixed: calibration validation gaps, paired-output overwrite risk, silent front-session truncation, stale recording band, misleading passive-tool documentation. Test harness workaround documented.

Unresolved: planner missing-layer/exact-tip boundary; unguarded historical-output writers; spatial/calibration/energy/global-registration limitations. See FINDINGS.md. No claim of exhaustive semantic verification of every script.

## 3. Scientific integrity checks

| Component | Result |
|---|---|
| Mz | Active real path uses canonical Welch → 1–20 Hz power → log1p; raw real window reproduced; 1,427-label SD 0.184325. |
| Dataset splits | Saved train/val/test group keys disjoint, 885 identities unchanged; cross-block footprint independence not certified. |
| Camera | Legacy pose exact, six-axis/invalid-template tests pass; full image recut not run. |
| UAV/front pairing | 885 matched IDs, Mz, run/site/split fields; first pair image hashes preserved. |
| LiDAR | Real first patch: 16 scans, 5,657 points, seven features reproduced within 1e-10; packet decoder official-node validation not repeated. |
| Energy | Units/sign/idle subtraction inspected; motor energy remains proxy, battery absolute scale unresolved. |
| Planner | Saved routes reproduce; missing safety/exact-tip boundary unresolved; no physical motion. |
| Registration | Local coordinates preserved; saved GNSS RMS 26.19 m is unsuitable for route execution. |

All 18 requested red flags have explicit dispositions in FINDINGS.md. No new model/UAV superiority claim.

## 4. Test results

| Phase | PASS | FAIL | SKIP | Notes |
|---|---:|---:|---:|---|
| Before cleanup | 390 | 0 assertion failures | 2 | Original combined command: 2 collection errors; importlib retry: 42 setup errors; recovered with separate invocation. |
| After cleanup | 406 | 0 | 2 | Zero collection/setup errors using documented split invocation. |

Baseline successful/recovered runs: 44.42 + 0.20 + 9.53 s; final: 37.668 + 0.174 + 9.405 s (not comparable performance trials).
New boundary tests initially reproduced 13 failures; one recorder test failed after metadata change due to its implicit default dependency. Explicit unsupported-band fixture restored its intended check; all failed logs retained. Syntax: 285 Python / 13 shell / 5 JSON config checks pass. No colcon/live ROS test run; no ROS implementation changed.

## 5. Performance

| Component | Before | After | Change |
|---|---:|---:|---:|
| Saved-map shortest route | 0.272 s | 0.283 s | +4.4% |
| Saved-map least-cost route | 0.298 s | 0.297 s | −0.4% |

Bounded Mz, saved-metric and LiDAR observations: PERFORMANCE.md. Single trials, shared host/caches: no statistically supported slowdown claim. Full patch cutting/inference/assembly benchmarks and peak RAM not run. No numerical optimization.

## 6. Cleanup completed

| File | Change | Why |
|---|---|---|
| scripts/field/front_camera_model.py | Finite, positive-height, explicit-schema/six-value checks | Reject unusable calibration; preserve legacy projection |
| scripts/field/build_paired_view_datasets.py | Preflight all fresh destinations | Preserve existing manifests/hardlinks |
| scripts/field/cut_front_camera_patches.py | Equal input-list lengths | Prevent silently dropped sessions |
| config/field/j100_0751_recording.json | Future band metadata 1–20 Hz | Match real 50 Hz label protocol |
| scripts/field/tests/test_scientific_boundaries.py | 15 explicit fixture cases | Lock validation, fresh pairing and preservation behavior |
| scripts/field/tests/test_record_outdoor.py | Explicit invalid-band fixture; readiness test | Decouple test intent from default metadata |
| scripts/field/README.md; scripts/tests/README.md | Safety exception and offline commands | Avoid unsafe discovery/execution assumptions |
| docs + Graphify | Findings, tracker, handoff, refreshed graph | Reproducible review trail |

## 7. Code deliberately NOT removed

Historical drone_lane/process_drone_video, two LiDAR builders, simulation/Gazebo tools, duplicate DINO/hash/bootstrap helpers, earlier result runners and quarantine evidence retained. No candidate established SAFE_TO_REMOVE; exact AST duplicates recorded in DUPLICATES.json. Generated Graphify wiki pages were replaced by the standard rebuild, not treated as experiment evidence.

## 8. Remaining technical debt

Ten ranked items in FINDINGS.md: planner safety; output overwrite; generic Mz band validation; spatial independence; model/statistics provenance; calibration/pair provenance; LiDAR boundaries; energy/registration; fragile tooling; environment/test coverage.

## 9. Behavior changes

**NO INTENDED SCIENTIFIC BEHAVIOR CHANGES for valid existing inputs.** Explicit interface changes: invalid calibration and unequal input lists rejected; existing paired destinations refused; new recorder metadata declares 1–20 Hz. Historical labels, thresholds, splits, hyperparameters and calibration values unchanged.

## 10. Research outputs verified unchanged

88 reference file hashes identical; 885 paired identities; real raw Mz 0.20758533925745615 vs saved rounded 0.20759; first real LiDAR feature row; all ResNet18/DINOv2/DINOv3 RMSE/MAE across three seeds, constant RMSE 0.230615537818083; fold group IDs; 918×466 local map; shortest 173.90 m and least-cost 176.83 m paths cell-identical. REGRESSION_MATRIX.md distinguishes reproduction from hash preservation and unrun full recuts/bootstrap CI replay.

## 11. Files changed

FILES_CHANGED.md lists tracked source/docs/config and generated Graphify changes; audit artifacts are all in `results/20261011_code_health_audit/`. Fixture temp directories are explicitly test evidence, not research datasets. No large experiment data staged.

## 12. Master tracker

`docs/SAFIR_MASTER_EXECUTION_PLAN.md` updated: **YES**, section CODE HEALTH / REGRESSION AUDIT. Knowledge base and current handoff updated. No commit under the user's explicit instruction.

## 13. Recommendation

**FIX REGRESSIONS BEFORE NEW EXPERIMENTS** that rely on planner safety or unguarded outputs. Existing checked results remain usable for offline reporting within their stated scientific limits. This audit does not authorize physical robot motion.
