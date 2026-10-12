# Safe baseline — before source edits

Interpreter: .venv-terrain/bin/python (Python 3.10), PYTEST_DISABLE_PLUGIN_AUTOLOAD=1, HF_HUB_OFFLINE=1, TRANSFORMERS_OFFLINE=1. All fixture artifacts under this audit folder; no ROS publishers or simulator launched. Existing model tests explicitly select CPU; unchanged test semantics, not research training. CUDA arithmetic independently passed; NVML driver/library mismatch prevents nvidia-smi monitoring. No driver change.

| Invocation | Pass | Fail | Error | Skip | Seconds |
|---|---:|---:|---:|---:|---:|
| pytest -q ml scripts/tests scripts/field/tests scripts/aerial_demo/tests | 0 | 0 | 2 collection | 0 | 1.29 |
| same with --import-mode=importlib | 256 | 0 | 42 setup | 0 | 44.42 |
| pytest -q ml/energy ml/terrain_costs | 42 | 0 | 0 | 0 | 0.20 |
| pure terrain_geometry + experiments/wp5_evaluation/tests + simulation/hercules/jackal_j100/tests | 92 | 0 | 0 | 2 | 9.53 |

**390 distinct tests pass, 0 assertion failures, 2 skipped.** Two broad-run harness problems are PREEXISTING: duplicate DINO test basenames in default mode; installed pytest 6.2.5 importlib handling of package __init__ relative imports (42 setup errors). Those 42 tests pass in normal import mode. Preserve before*.log/xml, labels_before.*, extra_before.*. Test execution paths are in JUnit XML; ROS lifecycle/publisher tests intentionally excluded, not counted as pytest skips.

Safe final suite: importlib mode for broad suite excluding ml/energy and ml/terrain_costs, normal mode for those two modules; pure ROS geometry and historical offline tests separately. No dependency upgrades.
