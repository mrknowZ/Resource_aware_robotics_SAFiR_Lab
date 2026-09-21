# Outdoor capture software preparation — 2026-09-21

Status: **local software checks passed; physical field readiness not established**.
Git commit: `9f2cf40bce04db1d0298c60567c087c33a068e50` with pre-existing and task-specific working-tree changes.
`source_manifest.json` fingerprints the field kit. Existing user changes to the
HERCULES importer, context-window pipeline, simulation scripts and results were
not reverted; the task's pipeline change is the X/Y candidate-projection correction.

## Changes

- Replaced the field shell recorder's wrong namespace, partial-topic success,
  broad fallback and shell eval with a passive Python recorder and explicit JSON
  topic configuration for `/j100_0751` / VLP-16 / D435.
- Required acquisition checks for IMU, odometry, clouds, RGB/depth, CameraInfo,
  TF and battery; optional GNSS/scan/diagnostics/command subscriptions.
- Saved config/topic/source/QoS/provenance snapshots; graceful recorder-only stop,
  disk-reserve guard, bounded default recording and preserved failure evidence.
- Added read-only postflight decoding/count/rate/gap/geometry/TF checks, metadata
  consistency and hashes. `research_ready` always remains false.
- Corrected aerial-view ranking to project x,y consistently with cropping; added
  an asymmetric two-view regression fixture.
- Added operational runbook and updated the equipment/status documentation.

## Verification

Ran under the existing ROS 2 Humble environment. Automatic pytest plugin loading
was disabled because the desktop's installed pytest/anyio versions conflict;
no dependency versions or system settings were changed.

```bash
source /opt/ros/humble/setup.bash
PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python3 -m pytest -q -p no:cacheprovider scripts/field/tests ml/aerial_features/tests ml/terrain_costs/test_labels.py ml/data_readiness/tests
```

**68 passed in 11.57 s** — `tests.txt`. Tests explicitly identify constructed data
as fixtures; the dummy recorder subprocess never imports ROS. No fixture data
were substituted into real captures. The first added projection test initially
hit the existing split-leakage guard because test images were duplicated across
splits; the ranking-only fixture was narrowed to one split without changing the
production guard. The first batch had 29 passes / 1 failure, then 66 passed, then
68 passed after metadata/lifecycle validation improvements.

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 colcon --log-base /tmp/outdoor_capture_colcon_logs build --packages-select resource_aware_bringup --build-base /tmp/outdoor_capture_colcon_build --install-base /tmp/outdoor_capture_colcon_install --event-handlers console_cohesion+
PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 colcon --log-base /tmp/outdoor_capture_colcon_test_logs test --packages-select resource_aware_bringup --build-base /tmp/outdoor_capture_colcon_build --install-base /tmp/outdoor_capture_colcon_install --event-handlers console_cohesion+
colcon test-result --test-result-base /tmp/outdoor_capture_colcon_build --verbose
```

Build: 1 package successful. **76 package tests, zero failures/errors/skips**.
Logs: `colcon_build.txt`, `colcon_test.txt`, `colcon_test_result.txt`. Build/install
outputs were isolated under /tmp; no running ROS stack was changed.

Shell syntax, Python AST parsing, offline CLI help/config and installed Humble
QoS parsing passed. The first manual QoS-parser probe incorrectly passed one
profile rather than the API's topic-to-profile dictionary; the corrected probe
accepted every configured topic profile. No live recorder was launched here.

## Real evidence check

Read the existing September 21 outdoor SQLite bag without replay. Direct inventory
is `/tf_static`: **2 messages**. The new field audit reports blocked due to missing
required streams (it expects namespaced TF too). Initial/final audit JSON files
are retained; the final one also includes all actual topic counts and metadata
consistency. Source bag SHA-256 hashes matched between audits; no capture changed.

## Remaining blockers and next action

Source this code on the field laptop, verify actual topic names/types and run a
secured stationary preflight, then the 60-second smoke recording described in
`docs/guides/JACKAL_OUTDOOR_CAPTURE.md`. No live topics, camera contents, point
returns, sustained recording throughput, robot controls or UAV flight have been
verified during this task. Current depth/cloud checks validate buffer structure,
not that every physical return is valid.

The hardware IMU, rate/filter/bias, common-frame pose, camera calibration,
UAV video timing and real calibrated bag/video adapter remain outstanding for
paired terrain research. At 50 Hz the original 1–30 Hz Mz band is unsupported.
Do not treat acquisition PASS as dataset/model/field acceptance. No training,
navigation, physical motion, UAV commands, firmware change or data fabrication
occurred.

Experiment fields: robot/simulator = offline software only; planner/path length/
mission/coverage/energy = N/A; CPU/GPU/RAM/temperature profiling = not collected
for this software verification. No physical performance metrics are claimed.
