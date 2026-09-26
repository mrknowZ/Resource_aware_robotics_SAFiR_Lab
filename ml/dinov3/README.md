# DINOv3 feature adapter

Status: planned M4 comparison, explicitly requested alongside DINOv2. No implementation or trained artifact exists. Pin checkpoint, license, dependency versions, input preprocessing and feature pooling before use. Use the same accepted patches, labels and site splits as the constant/ResNet18/DINOv2 comparisons; document head dimensions and resource budgets. See ../../docs/plans/RESEARCH_SCOPE.md.

## Added 2026-09-25

**The status line above is out of date.** DINOv3 is implemented, tested and has been run inside the
2026-09-24 cross-validations. Everything below was read from the code on 2026-09-25.

### What this is

A frozen DINOv3 feature extractor plus a small trainable regression head, with the same `train` /
`evaluate` interface, manifest, normalization and `--allow-fixture` guard as
`ml/traversability/baseline.py` and `ml/dinov2/regressor.py`. It reuses
`ml.traversability.baseline.{load_manifest, normalization, errors, predictions}`, so all three models
see identical patches, labels and splits.

| File | What it does |
|---|---|
| `features.py` | `load_backbone()` loads `facebook/dinov3-vits16-pretrain-lvd1689m` with `transformers.AutoModel` and freezes every parameter; `preprocess()` applies ImageNet mean/std; `grid_size()` requires a multiple of 16 px; `patch_tokens()` drops the CLS and register tokens; `pooled_features()` mean-pools to one 384-d vector |
| `regressor.py` | `Patches` dataset (patch path containment and SHA-256 check), `DinoV3Regressor` (frozen backbone + head `384 → 256 → 64 → 1`, ReLU, sigmoid), `train` / `evaluate`, CLI `main()` |
| `tests/` | Fixture-only tests with a random-weight stub backbone, plus one opportunistic real-model test. See [tests/README.md](tests/README.md) |

Defaults: `--pixels 224` (14 × 14 = 196 tokens), `--epochs 5`, `--batch-size 16`, `--lr 5e-5`,
`--seed 42`, `--device cpu`, `--threads 2`. `scripts/loro_cv.py` passes its own `--epochs` (default 40)
and `--device` (default `cuda`).

### Provenance, weaker than DINOv2

`config.json` records the model **name** only. Unlike `ml/dinov2/`, no weights hash or model revision is
pinned or checked; `evaluate` refuses only when the model name changed. The local Hugging Face cache on
this desktop holds snapshot `114c1379950215c8b35dfcd4e90a5c251dde0d32` of the model
(`~/.cache/huggingface/hub/models--facebook--dinov3-vits16-pretrain-lvd1689m`). Whether
`from_pretrained` contacts the network when the model is already cached is unverified; set
`HF_HUB_OFFLINE=1` to be sure.

### How to run

Needs `transformers`. Use the terminal's `python3` (`/home/holetown/ros2_env/bin/python3`): the
2026-09-24 evaluations ran under it (numpy 2.2.6 in their `config.json`) and `tools/rae` uses it.
`.venv-terrain/bin/python` also has `transformers` (numpy 1.21.5). System `/usr/bin/python3` lacks it.

```bash
cd /home/holetown/resource_aware_exploration
python3 -m ml.dinov3.regressor train    <dataset.json> <new_run_dir> --metric Mz --device cuda
python3 -m ml.dinov3.regressor evaluate <dataset.json> <new_eval_dir> --checkpoint <new_run_dir>/best.pt --device cuda
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 env -u PYTHONPATH .venv-terrain/bin/python -m pytest -q ml/dinov3/tests   # 8 passed 2026-09-25
```

Normally it is run by `scripts/loro_cv.py --models dinov3` (see [`scripts/README.md`](../../scripts/README.md)).

### Results so far

In the 2026-09-24 Cesium rounds DINOv3 did not beat the constant predictor and was worse than it on MAE
in round 2 — a null result that reflects the simulator, not DINOv3 in general
([`docs/status/PROJECT_STATUS_2026-09-24.md`](../../docs/status/PROJECT_STATUS_2026-09-24.md)).

### Related

[`../README.md`](../README.md) · [`../dinov2/README.md`](../dinov2/README.md) ·
[`literature/dinov2_dinov3.md`](../../literature/dinov2_dinov3.md) · [`docs/CODEBASE_MAP.md`](../../docs/CODEBASE_MAP.md)
