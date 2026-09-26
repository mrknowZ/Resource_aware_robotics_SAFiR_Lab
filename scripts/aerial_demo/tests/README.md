# scripts/aerial_demo/tests/ — tests of the DINOv2 demo helpers

Unit tests of the pure helper functions in `../capture_rgb.py` and `../represent.py`. They load the
two scripts by file path, use tiny hand-made arrays, and need no ROS, no GPU and no DINOv2 weights.

| File | What it tests | Status |
|---|---|---|
| `test_demo.py` | BGR decoding with row padding; rejection of a bad image payload; k-means grouping is reproducible; A* avoids an expensive shortcut and rejects invalid input; PCA of a constant input stays finite. | test (6 tests; pass) |

## How to run

```bash
cd /home/holetown/resource_aware_exploration
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 /usr/bin/python3 -m pytest -q scripts/aerial_demo/tests
```

6 passed on 2026-09-25.

## Related

- [`../README.md`](../README.md) — the demo.
- [`../../README.md`](../../README.md) — index of all scripts.
