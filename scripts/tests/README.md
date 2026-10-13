# scripts/tests/ — research-integrity tests

Fixture-only tests of the guards that stop the evaluation and import code from producing a
plausible but wrong result. No research data is used and nothing is trained. These guards exist
because of the 2026-09-17 fabrication incident (see `AGENTS.md`, "Research Integrity").

The standalone `run_fixture.py` command also lives here. From the repository
root, `python3 -m scripts.tests.run_fixture` creates the explicitly synthetic
`tmp_fixture/` dataset. It is a pipeline check, not research evidence.

| File | What it tests | Status |
|---|---|---|
| `test_research_integrity.py` | `scripts/loro_cv.py`: a failed child command keeps its log and stops the run; incomplete, duplicated, NaN or mismatched predictions are rejected; an existing fold folder is never overwritten; site leakage is rejected. `scripts/import_scripted_capture.py`: staging uses the explicit historical settings file; pose dropouts are reported without modifying the fixture; an unknown clock is not certified. Fixtures come from `ml.aerial_features.hercules_fixture`. | test (12 tests; pass) |
| `test_path_follow.py` | `scripts/path_follow.py` (pure pursuit) on a simulated unicycle: converges from an offset, follows an L-shape and a U-turn without skipping ahead, rejects bad input. Not an integrity guard; kept here with the other script tests. | test (4 tests; pass) |
| `test_trajectory_outcomes.py` | `scripts/trajectory_outcomes.py` pure functions on synthetic tracks: a stall is attributed to its window, constant-speed window phases and times, a stuck drive ends with a stall window, roll/pitch from quaternions, distance to a polyline, time lost of a slow stretch, 1 s moving speed sees a 1 s dip, bootstrap on identical drives has no spread. | test (9 tests; pass) |
| `test_trajectory_test_area.py` | `scripts/trajectory_test.py` area options on synthetic inputs: default geometric score uses the label area and adds no keys, `--area-label known` uses the survey-region area, `validate` output must be every scan, reference truncation/projection, `reach-plans` cuts only non-completed drives and is detected as post-drive. | test (5 tests; pass) |
| `test_drive_control.py` | `scripts/drive_control.py`: with the brake off `speed_command` equals the old inline controller of `drive_straight_capture.py` on 5000 random inputs; brake mode sends negative throttle above the deadband (capped, integral frozen) and never exactly 0 below it; lane projection and cross-track sign. | test (4 tests; pass) |

## How to run

From the repository root (the test imports `scripts.loro_cv` as a package path):

```bash
cd /home/holetown/resource_aware_exploration
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 /usr/bin/python3 -m pytest -q scripts/tests
```

`PYTEST_DISABLE_PLUGIN_AUTOLOAD=1` avoids a crash from ROS pytest plugins
(`docs/knowledge_base/tooling.md`). The audit ran it with system python3 (passes); it was re-run on
2026-09-25 together with `scripts/field/tests` and `scripts/aerial_demo/tests`: 36 passed.

## Inputs and outputs

Inputs: synthetic fixtures built in pytest's temporary folder. Outputs: none kept.

## Combined offline suite (2026-10-11 audit)

The installed pytest has two collection limitations: duplicate DINO test basenames in normal mode,
and package-relative imports in `ml/energy` and `ml/terrain_costs` in importlib mode. Run these separately:

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 .venv-terrain/bin/python -m pytest --import-mode=importlib -q ml scripts/tests scripts/field/tests scripts/aerial_demo/tests --ignore=ml/energy --ignore=ml/terrain_costs
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv-terrain/bin/python -m pytest -q ml/energy ml/terrain_costs
PYTHONPATH=ros2_ws/src/terrain_geometry PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv-terrain/bin/python -m pytest --import-mode=importlib -q ros2_ws/src/terrain_geometry/test/test_core.py ros2_ws/src/terrain_geometry/test/test_geometry.py ros2_ws/src/terrain_geometry/test/test_visualization.py experiments/wp5_evaluation/tests simulation/hercules/jackal_j100/tests
```

Use a fresh `--basetemp=results/<audit>/fixture_<phase>` and `--junitxml=results/<audit>/<phase>.xml`
for retained audit evidence. These tests include explicitly CPU-bound fixture/model checks; they are
not research training. No live ROS lifecycle/watchdog tests, simulator scripts or operator motion tools
belong in this offline invocation. Do not use unrestricted repository-wide pytest discovery.

## Related documentation

- [`../README.md`](../README.md) — index of all scripts.
- [`../../docs/audit/REPO_AUDIT_2026-09-25.md`](../../docs/audit/REPO_AUDIT_2026-09-25.md) — test results per folder.
- `AGENTS.md` — research-integrity rules.
