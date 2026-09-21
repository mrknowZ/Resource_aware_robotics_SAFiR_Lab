# Jackal + Mini 5 Pro outdoor recording

Prepared 2026-09-21. **Software preparation, not physical field acceptance.**
Equipment: `/j100_0751`, VLP-16, D435, Mini 5 Pro; see
[equipment inventory](../reference/FIELD_EQUIPMENT.md). No commands in this
guide drive Jackal, launch navigation, operate the UAV or change robot services.

## 1. Before leaving

Use the field laptop's existing ROS 2 Humble environment. Do not source a
HERCULES/simulation overlay. No Python package installation is needed for the
recorder: Python 3.10 standard library plus the existing Humble `rclpy`,
`rosidl_runtime_py`, message packages, `ros2bag` and SQLite rosbag storage.
The ML environment is separate and is not needed on the robot/laptop.

From the repository root:

```bash
source /opt/ros/humble/setup.bash
# Also source your EXISTING field robot overlay if it is normally required.
python3 scripts/field/record_outdoor.py describe
ros2 topic list -t
```

Compare the discovered topic names/types with
[`config/field/j100_0751_recording.json`](../../config/field/j100_0751_recording.json).
The config supports two common D435 naming layouts but refuses ambiguous
matches. If your names differ, copy the config and edit **topic candidates** to
the observed names, then use `--config /path/to/field_config.json`. Global TF
topics must be explicitly configured if your actual deployment uses them.
Do not disable required streams merely to obtain a green result.

Required: IMU, odometry, VLP-16 PointCloud2, D435 RGB/depth with CameraInfo,
dynamic/static TF, battery. GNSS, scan, diagnostics and command messages are
recorded when their configured names/types are found; missing optional streams
are reported. Command topics are only subscribed/recorded. If your command type
is Twist rather than TwistStamped, set its type to the discovered value.
GNSS is optional for acquisition because a calibrated independent local pose
reference can replace it; paired research data still require a valid pose source.

## 2. Secured stationary preflight

Have a trained human secure Jackal and inspect the site/stop system before
working beside it. The UAV can remain off during the ground recording test.

```bash
python3 scripts/field/record_outdoor.py preflight \
  --output /tmp/jackal_preflight_01.json
```

Use a new output filename each time. This discovers topics, samples messages
for 10 seconds and exits. Inspect `errors`, `warnings`, `streams` and
`remaining_checks`. It checks types, payload structure, acquisition rates,
timestamp order/gaps, image/CameraInfo agreement, TF parent conflicts and
battery voltage. CameraInfo is saved in the report. It does not prove visual
quality, valid depth/point returns, sensor extrinsic calibration, TF connectivity
at every timestamp, IMU filtering or bias correctness.

`capture_checks_passed` means these acquisition checks passed. It **always**
reports `research_ready: false`: you must still validate calibration, clocks,
pose and UAV pairing. A 50 Hz IMU can pass the minimum recording-rate check but
will explicitly fail the Nyquist check for 1–30 Hz labels. Do not upsample it
or change its rate/filter configuration without model-specific verification.
The minimum stream rates are liveness thresholds, not factory specifications.

Missing sensors, wrong message types, invalid payloads, conflicting transforms,
or inadequate recording rates block the normal recorder. Diagnose with
[`collect_stationary_diagnostics.sh`](../../scripts/field/collect_stationary_diagnostics.sh)
and the [sensor-fix plan](../plans/JACKAL_SENSOR_FIX_PLAN.md). No unsafe motion or
data-validation bypass is provided.

## 3. Record and inspect a 60-second smoke test

```bash
bash scripts/record_jackal_outdoor.sh stationary_smoke "$PWD/rosbags" --duration 60
```

The wrapper no longer sources machine-specific paths, uses `eval`, or falls back
to recording every topic/TF alone. It passes arguments as a list to the Python
recorder. The recorder repeats live preflight, refuses a failed check, selects
only approved topics and saves the source/configuration snapshot. Static TF uses
reliable transient-local QoS; dynamic streams use compatible best-effort QoS.

The default requires 20 GiB free before recording and stops its own recorder
at a 5 GiB reserve. These are initial guards, not a session capacity estimate.
Measure the first bag's size per minute and provide at least twice the expected
session storage. Use `--min-free-gib` and `--reserve-gib` to increase guards.
Image streams can consume gigabytes per minute. Avoid saturating the wireless
control link; if it cannot support the workload, pause and review the deployment
rather than silently moving logging onboard.

Output is a new UTC-named session containing:

- `config.json`, `selection.json`, `provenance.json`, `source_snapshot/`;
- `preflight.json`, editable `field_notes.json`;
- `qos.yaml`, `command.json`, `recorder.log`, `recorder_exit.json`;
- `bag/` with split SQLite files and metadata;
- `postflight.json`: every selected topic decoded, counts/rates/gaps, TF and
  image-info checks, source bag hashes, errors and remaining acceptance checks.

Ctrl+C or the configured duration gracefully stops **only** the recorder process
group. Disk-reserve stops, recorder failures and incomplete bags are failures,
even if some messages were captured. Partial/failed recordings are retained.
Exit code 0 means acquisition checks passed; exit code 2 means blocked/failed.
Do not kill the machine's ROS stack to end recording.

Read the postflight report before collecting another run. If needed, repeat the
offline audit without any playback or connection to the robot:

```bash
python3 scripts/field/record_outdoor.py audit \
  --session /path/to/the_session --output /tmp/postflight_recheck_01.json
```

Offline audit uses the session's saved configuration/selection, not today's
defaults. Source Humble for message decoding; it creates no ROS node. Do not
replay command-containing bags on the live robot network. The existing
September 21 TF-only bag is preserved as failed evidence.

## 4. Human-controlled paired capture

Proceed only after the ground smoke test and human safety/calibration checks.
Use a dedicated Jackal driver, dedicated UAV pilot and observer/recorder. Agree
the STOP call, controlled area, stopping space and aircraft emergency procedure.
Pilot verifies permissions, airspace, weather, reserve and landing area. No one
operates both vehicles simultaneously.

Proposed first capture: short level lane, human checkout at low speed, then a
steady approximately 0.3 m/s straight pass if the human confirms it is safe.
Starts, turns and stops are outside accepted label windows. Hold the UAV at a
stable viewpoint and photograph the ground before the Jackal crosses it.
Use an altitude chosen by the pilot for legal/safe operation and calibrated
coverage; do not treat 10 m as a universal safe or sufficient altitude.

For Mini 5 Pro, use original landscape 4K/30 fps video, 1x zoom, downward
gimbal, consistent optical settings; no ActiveTrack or slow-motion mode in the
pilot. Verify an original video sample decodes before leaving. Save original
MP4 and any available logs after landing, not only a controller preview/cache.
The ground recorder does not connect to or control DJI equipment. No DJI SDK or
telemetry export capability is assumed.

Keep surveyed ground markers and independent check points visible. Estimate
per-frame homographies for the actual recording mode; do not assume a hovering
camera has a fixed transform. Record beginning/end synchronization evidence and
fit offset/drift from video time to robot time with measured residuals. A wall
clock filename is not an exposure timestamp. A raised robot marker needs its
height and base offset accounted for. Save raw pose/IMU clocks unchanged.

```bash
bash scripts/record_jackal_outdoor.sh lane01 "$PWD/rosbags" --duration 120
# For manual stop instead: --duration 0, then Ctrl+C when safely finished.
```

This is a recording command only; it is not a driving/flight authorization.
Record 10–15 s before movement and a stationary tail. Verify one pass on site
before expanding to additional surfaces/repeats. Document site/run/physical lane,
operators, weather, payload/tire pressure, speed, interventions, camera settings,
calibration and clock references in `field_notes.json`. Unmeasured experiment
quantities remain null with explanations, never invented values.

Copy raw UAV files into a separately identified session folder, list names and
hashes in the notes/manifest, and keep two verified copies of both robot and UAV
data before leaving. Never overwrite failed recordings or raw sensor values.

## 5. What remains before training

- Identify the physical IMU; resolve stationary bias and support for the chosen
  frequency band. The last verified bag's 50 Hz cannot reproduce 1–30 Hz.
- Validate independent metric pose, camera calibration, IMU-to-base alignment,
  clock mapping and image-to-ground registration on actual field data.
- A real ROS bag/UAV-video-to-manifest adapter is still needed for calibrated
  patch generation. The HERCULES importer must not relabel field data or invent
  its transforms. Keep the capture even if downstream processing is blocked.
- The X/Y error in aerial candidate ranking is corrected and fixture-tested.
  This is a software fix, not evidence of actual field registration accuracy.
- Use actual speed/patch length for label windows. First validate one genuine
  paired pass and repeated responses; only then design independent-site model
  splits. No fake site IDs or simulated data relabeled as real.

No ROS package architecture, drivers, controllers, motor safety, UAV firmware,
simulation state or physical robot settings were changed for this workflow.
