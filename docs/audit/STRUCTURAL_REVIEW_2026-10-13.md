# Structural review — 2026-10-13

Scope: static repository review, not a research-result validation or runtime certification.
User request interpreted as identifying structural deterioration and suggesting improvements.
No code, datasets, models or simulator state changed. Output folder: docs/audit/.

## Priorities and evidence

| Priority | What happened / cause | Evidence inspected | Proposed improvement and acceptance gate |
|---|---|---|---|
| P0 | Storage pressure threatens new captures and reproducibility; data and working environments share a nearly full filesystem. | `df -h .`: 1.9T total, 22G available, 99% used. Earlier handoff reported 2.2G; that older value is no longer current. | Add a read-only disk preflight to `rae`; estimate job output space before starting. Inventory and verify external backups before any cleanup. Preserve raw and quarantined evidence. No deletion performed. |
| P1 | Environment setup depends on a specific workstation and several Python environments. | `tools/rae` hardcodes simulator, ML, graph and Unreal paths; only ML has RAE_ML_PYTHON override. `ml/requirements-terrain.txt` pins NumPy 1.21.5 while the codebase map documents NumPy 2.2.6 for evaluation. These may be intentionally different environments, but the requirements file does not describe all roles. | Add `rae doctor` and explicit per-role environment manifests/config overrides. Gate: each role reports interpreter, dependencies, GPU capability where relevant, and missing paths without launching anything. Do not merge ROS and ML environments blindly. |
| P1 | Reusable logic is coupled to experiment scripts and dated session constants. | `scripts/field/raw_image_dataset.py` imports model helpers/constants from `dino_whole_frame.py`; `jackal_patch_study.py` modifies sys.path and imports sibling scripts, with BASE/FRONT/CAL/FIELD constants. | Extract stable I/O, projection and model helpers into existing ML packages incrementally; keep CLI wrappers. Put session choices in versioned configuration and record resolved configuration in each output. Gate: same fixture outputs and preserved historical experiment settings. |
| P1 | A green subset of tests can be mistaken for full coverage. Test execution is fragmented. | Last cleanup command covers scripts tests and ml/costmap; `scripts/tests/README.md` documents three separate offline invocations because of collection/import limitations. No tracked .github workflow or root pyproject found in git inventory. | Add `rae test offline` to run the existing safe groups, collect all exit codes and summarize pass/fail/skip counts. Keep ROS integration separate. Gate: a failed group makes the overall command fail; no simulator or physical motion. Do not equate test passage with scientific validity. |
| P2 | CLI responsibilities have accumulated in one shell file. | `tools/rae`: 984 lines, including environment paths, help, process lifecycle, capture orchestration and backup policy. | Preserve `rae` as the public interface; separate configuration and cohesive command modules only when touched. Gate: identical help/argument dispatch and offline smoke checks; separately verify lifecycle behavior in simulation. Length alone is not proof of a bug. |
| P2 | Navigation documentation has drifted from source. | Cleanup record says `ml/dinov2/features.py` imports aerial_demo; inspected source instead imports ml.data_readiness.audit and contains only documentary references to that demo. CODEBASE_MAP foregrounds the older simulator pipeline while the active repair plan concerns Jackal paired imagery. | Correct the specific dependency claim and give the map explicit current Jackal and simulation entry paths. Add checks for referenced current entry-point paths. Do not remove a demo solely on this finding; other consumers need checking. |

## Recommended structure

Keep the existing top-level boundaries: `ml/` for reusable research logic,
`scripts/` for thin entry points, `ros2_ws/` for ROS interfaces, `config/` for
versioned settings, and `tools/rae` for everyday commands. Preserve output boundaries:
`experiments/` captures, `datasets/` datasets, `results/` evaluations, `models/` weights.
A wholesale directory rename would add migration risk without resolving the issues above.

First implementation batch: read-only `rae doctor`, environment-role documentation,
and `rae test offline`. Then extract one shared helper at a time with behavior checks.
Do not expand into deferred exploration/JAFAR/RL.

## Verification and limits

Graphify freshness check: CURRENT, 292 source hashes. Consulted COMPASS and relevant
jackal_patch_study/output_safety graph nodes, verified findings against source.
Read prior tooling lessons, cleanup audit and the active methodology repair plan.
No tests or heavy computations run for this documentation-only review; prior test totals
are historical evidence, not rerun results. No real-data or paper-equivalence claims checked.
Registration and independent-site collection remain research gates per the repair plan.
Existing deleted log symlinks and untracked experiment/result files were left untouched.
