# scripts/field/ — passive Jackal field recording

Tools for recording a real Clearpath Jackal (`/j100_0751`) outdoors with ROS 2. They **only listen**:
they discover topics, sample them, record a rosbag and audit it. They never publish velocity,
never send navigation goals and never change robot services or parameters. A field evaluation still
needs separate approval (`AGENTS.md`, "Physical Robot Safety"). As of 2026-09-25 these tools are
current for field work but dormant: the recent work was in simulation.

## Contents

| File | What it does | Status | Interpreter |
|---|---|---|---|
| `record_outdoor.py` | Passive ROS 2 capture with four modes: `describe` (offline; prints the configured streams), `preflight` (samples each topic for `--probe-seconds` and checks rates and types), `record` (runs `ros2 bag record` into a new folder after a passing preflight), `audit` (offline check of a recorded session). Reads `config/field/j100_0751_recording.json` by default. Reports acquisition checks only; it never claims calibration or research acceptance. | current (field, dormant) | system python3 with ROS 2 Humble sourced |
| `collect_stationary_diagnostics.sh` | Read-only snapshots, 8 s timeout each, into a **new** folder: clock/NTP and chrony state, ROS environment variables, node and topic lists, publishers of TF, IMU, scan and odometry, one IMU message, an `odom → lidar3d_0_laser` TF lookup, and node info and parameter reads. Refuses an existing folder. Usage: `NEW_OUTPUT_DIRECTORY [NAMESPACE]` (default `/j100_0751`). | current (field) | bash + ROS |
| `tests/` | Fixture tests of the recorder logic. See [tests/README.md](tests/README.md). | test (18 pass) | system python3 |

The wrapper `../record_jackal_outdoor.sh SCENARIO OUTPUT_BASE [flags]` runs `record_outdoor.py record`.

## How to run

On the field laptop, from the repository root, with its existing ROS 2 environment:

```bash
source /opt/ros/humble/setup.bash            # plus the robot overlay if you normally need it
python3 scripts/field/record_outdoor.py describe
python3 scripts/field/record_outdoor.py preflight --output /tmp/<new>_preflight.json
python3 scripts/field/record_outdoor.py record --scenario <name> --duration 60     # 0 = until Ctrl+C
python3 scripts/field/record_outdoor.py audit --session rosbags/<stamp>_<name> --output /tmp/<new>_audit.json
bash scripts/field/collect_stationary_diagnostics.sh <NEW_OUTPUT_DIRECTORY> [/j100_0751]
```

Other options of `record_outdoor.py`: `--config`, `--namespace`, `--output-base` (default `rosbags/`),
`--min-free-gib` (default 20), `--reserve-gib` (default 5). The exact sequence is in
[`docs/guides/JACKAL_OUTDOOR_CAPTURE.md`](../../docs/guides/JACKAL_OUTDOOR_CAPTURE.md).

The recording config lists a `cmd_vel` stream. It is **subscribed and recorded only**, never published.

## Inputs and outputs

- Input: live ROS 2 topics of the robot; `config/field/j100_0751_recording.json`.
- Output of `record`: `rosbags/<UTC stamp>_<scenario>/` with `bag/`, `config.json`, `selection.json`,
  `preflight.json`, `provenance.json` and `source_snapshot/` (a copy of the recorder). `preflight` and
  `audit` write the JSON given by `--output`. Report files are opened in create-only mode and never
  overwrite evidence.

## Related

- [`../README.md`](../README.md) — index of all scripts.
- [`docs/guides/JACKAL_OUTDOOR_CAPTURE.md`](../../docs/guides/JACKAL_OUTDOOR_CAPTURE.md) — field procedure.
- [`docs/reference/FIELD_EQUIPMENT.md`](../../docs/reference/FIELD_EQUIPMENT.md) — equipment.
- [`config/README.md`](../../config/README.md) — the recording config.
- `ml/data_readiness/` — read-only inventory of recorded bags.
