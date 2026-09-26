# ml/dinov3/tests/ — tests of the frozen DINOv3 regressor

Fixture-only tests of `ml/dinov3/features.py` and `ml/dinov3/regressor.py`. Most tests use
`stub_backbone.py`, a random-weight strided convolution that only mimics the Hugging Face output
(`last_hidden_state`, register tokens). It is not DINOv3. Data come from `ml.aerial_features.fixture`.

| File | What it tests | Tests |
|---|---|---|
| `test_features.py` | `grid_size` rejects sizes that are not multiples of 16; ImageNet normalization matches a manual calculation; bad shapes and non-finite input rejected; **opportunistic real test**: loads `facebook/dinov3-vits16-pretrain-lvd1689m` through `transformers`, checks frozen parameters and 384-d tokens (skipped, not failed, if the model cannot be loaded — the test's comment says it may reach the Hugging Face hub when the model is not cached) | 4 |
| `test_regressor.py` | One scalar output and a frozen backbone; the head matches `384 → 256 → 64 → 1`; a fixture train → evaluate run with its integrity checks; `evaluate` refuses a stub/real backbone mismatch | 4 |
| `stub_backbone.py` | The stand-in backbone (not a test) | — |

## How to run

Needs `transformers`: `.venv-terrain` (used here) or the terminal's `python3` (`~/ros2_env`).
`/usr/bin/python3` lacks it.

```bash
cd /home/holetown/resource_aware_exploration
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 env -u PYTHONPATH .venv-terrain/bin/python -m pytest -q ml/dinov3/tests
```

8 passed on 2026-09-25 (the real-model test ran, because the model is in the local Hugging Face cache).

> **Run this folder on its own.** It has the same file names as `ml/dinov2/tests` and neither folder has
> an `__init__.py`, so collecting both in one pytest call fails (audit A20).

## Related

[`../README.md`](../README.md) (the adapter) · [`../../dinov2/tests/README.md`](../../dinov2/tests/README.md) ·
[`../../README.md`](../../README.md) (all `ml/` packages)
