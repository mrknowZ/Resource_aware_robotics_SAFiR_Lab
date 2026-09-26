# ml/dinov2/tests/ — tests of the frozen DINOv2 regressor

Fixture-only tests of `ml/dinov2/features.py` and `ml/dinov2/regressor.py`. Most tests replace the real
network with `stub_backbone.py`, a random-weight strided convolution that only mimics the interface
(it is not DINOv2 and is never used outside these tests). Data come from `ml.aerial_features.fixture`.

| File | What it tests | Tests |
|---|---|---|
| `test_features.py` | `grid_size` rejects sizes that are not multiples of 14; ImageNet normalization matches a manual calculation; bad shapes and non-finite input rejected; missing repo or weights raise; a weights **hash mismatch** is refused before torch.hub is touched; **opportunistic real test**: loads the pinned checkpoint from `~/.cache/aerial_demo/` and checks frozen 384-d tokens (skipped, not failed, when the cache is absent) | 6 |
| `test_regressor.py` | One scalar output and a frozen backbone (no gradient reaches it); the head matches the documented `384 → 256 → 64 → 1` budget; a fixture train → evaluate run with its integrity checks; `evaluate` refuses a stub/real backbone mismatch | 4 |
| `stub_backbone.py` | The stand-in backbone (not a test) | — |

## How to run

Needs torch and torchvision: `.venv-terrain` (used here) or the terminal's `python3` (`~/ros2_env`).

```bash
cd /home/holetown/resource_aware_exploration
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 env -u PYTHONPATH .venv-terrain/bin/python -m pytest -q ml/dinov2/tests
```

10 passed on 2026-09-25.

> **Run this folder on its own.** `ml/dinov2/tests` and `ml/dinov3/tests` contain files with the same
> names (`test_features.py`, `test_regressor.py`, `stub_backbone.py`) and neither folder has an
> `__init__.py`, so collecting both in one pytest call fails with an import-name clash (audit A20).

## Related

[`../README.md`](../README.md) (checkpoint, licence, preprocessing) · [`../../dinov3/tests/README.md`](../../dinov3/tests/README.md) ·
[`../../README.md`](../../README.md) (all `ml/` packages)
