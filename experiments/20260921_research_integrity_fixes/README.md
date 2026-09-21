# Offline research-integrity fixes — 2026-09-21

Software regression verification and read-only HERCULES capture preflight.
No training, live capture, physical motion or simulator control occurred.
Analytic fixture tests are software evidence only, not research observations.

Changes and unresolved gates: `docs/status/ISSUE_RESOLUTION_20260921.md`.
Source revision/hashes: `source_manifest.json` (base commit plus edited sources).

## Validation

```bash
source /opt/ros/humble/setup.bash
PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python3 -m pytest -q -p no:cacheprovider \
  scripts/tests/test_research_integrity.py scripts/field/tests ml/aerial_features/tests \
  ml/terrain_costs/test_labels.py ml/data_readiness/tests
```

83 passed. Includes command-failure retention, exact prediction membership,
nonfinite/changed targets, no-overwrite, site-leakage rejection, explicit
historical settings, clock-blocked dataset generation, gap detection and camera
mount projection. No live timing/calibration performance is established.

Isolated ROS package verification:

```bash
colcon --log-base /tmp/research_integrity_colcon_logs build --base-paths ros2_ws/src \
  --packages-select resource_aware_bringup --build-base /tmp/research_integrity_colcon_build \
  --install-base /tmp/research_integrity_colcon_install
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 colcon --log-base /tmp/research_integrity_colcon_test_logs test \
  --base-paths ros2_ws/src --packages-select resource_aware_bringup \
  --build-base /tmp/research_integrity_colcon_build --install-base /tmp/research_integrity_colcon_install
colcon test-result --test-result-base /tmp/research_integrity_colcon_build --verbose
```

Build: one package succeeded. Colcon reports 76 tests, zero errors/failures/skips. Test results retained alongside this record.
CLI help for both updated scripts and `git diff --check` also checked.
Plugin autoload disabled because the system pytest/anyio versions conflict;
no environment dependencies installed or changed.

`capture_preflight.json` is a real read-only measurement of a **synthetic-domain
HERCULES capture**, not a fixture or real Jackal observation. Original pose/IMU
hashes verified unchanged. Its IMU-gap blocker remains; pose continuity passes
the stated 0.3 s criterion but does not certify clock alignment or geometry.

Experiment fields: planner/path length/mission area/energy/CPU/GPU/RAM/temperature
not collected (offline software maintenance; no mission). Dataset/model accuracy
not evaluated. No pretrained weight download or model comparison was performed.
