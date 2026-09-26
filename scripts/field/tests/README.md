# scripts/field/tests/ — tests of the passive field recorder

Synthetic-fixture tests of `scripts/field/record_outdoor.py`. They never touch a robot and are
never field evidence (the file's own docstring says so).

| File | What it tests | Status |
|---|---|---|
| `test_record_outdoor.py` | Config loading and the default `/j100_0751` namespace; TF-only discovery is blocked; wrong types and ambiguous cameras block the preflight; a 50 Hz IMU is not a pass for a 1–30 Hz label band; recording failures are rejected; arguments keep spaces without shell evaluation; reports never overwrite evidence; invalid IMU and timing are detected; a fixture SQLite bag is decoded offline and missing streams rejected; the recorder stops only its own child; `describe` is offline; a blocked preflight cannot start the recorder; battery and calibration checks. | test (18 tests; pass) |

## How to run

```bash
cd /home/holetown/resource_aware_exploration
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 /usr/bin/python3 -m pytest -q scripts/field/tests
```

18 passed on 2026-09-25. The audit lists it as needing ROS message packages ("S (+ROS msgs)").
It passed here with the shell's default `PYTHONPATH`, which includes `/opt/ros/humble`.

## Related

- [`../README.md`](../README.md) — the recorder.
- [`../../README.md`](../../README.md) — index of all scripts.
