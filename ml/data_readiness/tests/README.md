# ml/data_readiness/tests/ — tests of the read-only rosbag inventory

| File | What it tests | Tests |
|---|---|---|
| `test_audit.py` | `timing()` reports rate, non-increasing intervals and gaps correctly; `inspect_bag()` reads a small SQLite bag built in the test **without modifying it**; a Git LFS pointer file (a bag not yet downloaded) is detected | 3 |

## How to run

Interpreter: system python3. No ROS messages are needed (the tests use a hand-made SQLite file).

```bash
cd /home/holetown/resource_aware_exploration
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 /usr/bin/python3 -m pytest -q ml/data_readiness/tests
```

3 passed on 2026-09-25.

## Related

[`../README.md`](../README.md) (the inventory tool) · [`../../README.md`](../../README.md) (all `ml/` packages) ·
`rosbags/` (the recorded Jackal bags)
