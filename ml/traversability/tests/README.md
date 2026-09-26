# ml/traversability/tests/ — tests of the ResNet18 baseline

Fixture-only tests of `ml/traversability/baseline.py`. The dataset is built on the fly by
`ml.aerial_features.fixture` + `pipeline.build` and is marked `domain: fixture`, so training and
evaluation run only with the `--allow-fixture` guard. No research data, no pretrained weights.

| File | What it tests | Tests |
|---|---|---|
| `test_baseline.py` | Label normalization uses the training split only; the model returns one scalar per image and gradients flow; a full fixture train → evaluate run writes its outputs and passes the integrity checks | 3 |

## How to run

Needs torch and torchvision. `/usr/bin/python3` lacks torchvision, so use `.venv-terrain` (used here) or
the terminal's `python3` (`~/ros2_env`):

```bash
cd /home/holetown/resource_aware_exploration
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 env -u PYTHONPATH .venv-terrain/bin/python -m pytest -q ml/traversability/tests
```

3 passed on 2026-09-25.

## Related

[`../README.md`](../README.md) (the baseline) · [`../../README.md`](../../README.md) (all `ml/` packages)
