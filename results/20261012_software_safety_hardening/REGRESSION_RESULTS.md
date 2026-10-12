# Regression results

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

Evidence: golden_before.json, golden_final.json, planner_final.log, planner_replay.json. Bounded NumPy/CSV checks have no GPU implementation; no full-corpus/data regeneration. ROS motion/lifecycle/hardware integration and simulator execution remain untested in this session.

## Final static/build checks

129 changed/new Python files parse; two additional report/image CLI sentinel checks pass; `git diff --check` is clean.
Graphify rebuilt offline: 2,770 nodes, 6,650 edges, 307 source hashes; final freshness `CURRENT: 307 source hashes match`
(`graphify_build.log`, `graphify_check.log`). No ROS package code changed, so a colcon/hardware build was not performed.

Commands (from repository root; output paths/fixture basetemps are recorded in the XML/log filenames):

```sh
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 .venv-terrain/bin/python -m pytest --import-mode=importlib -q ml scripts/tests scripts/field/tests scripts/aerial_demo/tests --ignore=ml/energy --ignore=ml/terrain_costs
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv-terrain/bin/python -m pytest -q ml/energy ml/terrain_costs
PYTHONPATH=ros2_ws/src/terrain_geometry PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv-terrain/bin/python -m pytest --import-mode=importlib -q ros2_ws/src/terrain_geometry/test/test_core.py ros2_ws/src/terrain_geometry/test/test_geometry.py ros2_ws/src/terrain_geometry/test/test_visualization.py experiments/wp5_evaluation/tests simulation/hercules/jackal_j100/tests
.venv-terrain/bin/python results/20261012_software_safety_hardening/check_golden.py final
.venv-terrain/bin/python results/20261012_software_safety_hardening/check_planner.py
/home/holetown/.local/share/graphify-venv/bin/python scripts/build_knowledge_graph.py --check
```

Final Git check: HEAD advanced externally during this session from 146e71fc95bbb950a184d45264e01b7d46e78ea5 to 5d1d394ab092fb73d56f9cb67060aba885c4a3f1 (paper-comparison documentation and one knowledge-base lesson only). This agent issued no commit/push and did not revert that commit. Safety-hardening changes remain uncommitted; tested code was unaffected.
