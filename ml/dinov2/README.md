# dinov2

Status: implemented (software only). No research training result or trained checkpoint
is claimed; nothing here has been run against `real` or `synthetic` domain data.

## What this is

A frozen DINOv2 (ViT-S/14) feature extractor plus a small trainable MLP regression
head, with `train`/`evaluate` CLI subcommands mirroring
`ml/traversability/baseline.py`'s interface and conventions (training-only label
normalization, `--allow-fixture` guard, checkpoint + config + resource-usage output,
held-out `test` split never touched during training). It consumes the exact same
`dataset.json` manifest schema produced by `ml/aerial_features/pipeline.py`
(patches, `Mz`/`Momega` labels, `split`, `domain`), so a DINOv2 regressor and the
ResNet18 baseline can be trained/evaluated on identical patches, labels and splits
per [D-015](../../docs/status/DECISIONS.md).

- `features.py`: backbone loading, ImageNet-normalization preprocessing, frozen
  forward pass, and mean-pooling over patch tokens.
- `regressor.py`: `Patches` dataset, `DinoV2Regressor` (frozen backbone + MLP head),
  `train`/`evaluate` functions and CLI `main()`.
- `tests/`: fixture-only tests (see [Real vs. stubbed in tests](#real-vs-stubbed-in-tests)).

## Checkpoint, license, and preprocessing (pinned)

| | |
|---|---|
| Repository | `https://github.com/facebookresearch/dinov2.git` |
| Repo commit (local clone used) | `7764ea0f912e53c92e82eb78a2a1631e92725fc8` (`main`) |
| Variant | `dinov2_vits14` (ViT-S/14, no register tokens), feature dim 384 |
| Weights source URL | `https://dl.fbaipublicfiles.com/dinov2/dinov2_vits14/dinov2_vits14_pretrain.pth` |
| Weights SHA-256 (pinned) | `b938bf1bc15cd2ec0feacfe3a1bb553fe8ea9ca46a7e1d8d00217f29aef60cd9` |
| License | Apache License 2.0 (facebookresearch/dinov2; see the repo's `LICENSE` at the commit above) |
| Local cache paths | `~/.cache/aerial_demo/dinov2` (repo clone), `~/.cache/aerial_demo/dinov2_vits14_pretrain.pth` (weights) — same cache this project's `scripts/aerial_demo/represent.py` already populates and reads |
| Preprocessing | RGB, bilinear resize to a size that is a multiple of 14px (DINOv2's patch stride; default `224` = 16x16 = 256 tokens), then ImageNet mean/std normalization (`mean=(0.485,0.456,0.406)`, `std=(0.229,0.224,0.225)`) |
| Frozen/fine-tuned policy | Always frozen. `load_backbone()` sets `requires_grad_(False)` on every backbone parameter, and every backbone forward pass in `features.py` additionally runs under `torch.no_grad()`, independent of the parameter flags. Only the MLP head is trained. |
| Feature pooling | Mean pooling (global average) over DINOv2's `x_norm_patchtokens`, producing one 384-d vector per patch/image. Documented rationale in `features.pooled_features()`'s docstring: this matches the ResNet18 baseline's reduction to a single pooled vector per image before its own regression head, without adding extra learned pooling parameters to either side. |
| Regression head | `Linear(384,256) -> ReLU -> Linear(256,64) -> ReLU -> Linear(64,1) -> Sigmoid`. Matches the ResNet18 baseline's head *depth and hidden widths* (`[512,256,64,1]`); the input width follows the frozen backbone's native 384-d feature instead of padding/truncating to 512 (see `regressor.DinoV2Regressor` docstring). |
| Dependencies observed at implementation time | `torch==2.10.0+cu128`, `torchvision==0.25.0+cu128`, `numpy`, `Pillow==9.0.1`, `pytest==6.2.5`, Python 3.10.12 (recorded per-run in `config.json`'s `torch`/`torchvision`/`numpy` fields; **no GPU/CUDA use** — CPU-only per [D-008](../../docs/status/DECISIONS.md), the CUDA build already installed on this desktop is untouched and unused here) |

`load_backbone()` (in `features.py`) verifies the cached weights file's SHA-256
against the pinned hash above before loading, and refuses to proceed on a mismatch
or a missing repo clone/weights file. It never downloads anything — this mirrors
`scripts/aerial_demo/represent.py`'s existing loading pattern (same cache paths,
same `torch.hub.load(str(repo_path), 'dinov2_vits14', source='local', pretrained=False)`
call) exactly, so the two entry points share provenance and cannot silently diverge
onto different checkpoints.

## CLI usage

```
python -m ml.dinov2.regressor train   dataset.json output_dir [--metric Mz|Momega] [--epochs N] \
    [--batch-size N] [--lr F] [--seed N] [--device cpu] [--pixels N] \
    [--repo PATH] [--weights PATH] [--allow-fixture]
python -m ml.dinov2.regressor evaluate dataset.json output_dir --checkpoint best.pt [--allow-fixture]
```

`--pixels` must be a positive multiple of 14 (default `224`). `--repo`/`--weights`
default to the cache paths above. `--allow-fixture` is required (and refused
otherwise) whenever `dataset.json`'s `domain` is `fixture`, exactly like the ResNet18
baseline — this keeps synthetic test fixtures from ever being mistaken for research
evidence.

`train()` writes `config.json` (full provenance: checkpoint hash, repo commit,
license, pooling/head description, normalization stats, git commit/dirty flag,
dependency versions), `training.json` (wall time, CPU time, peak RAM, per-epoch
train/val loss history — no GPU is used, so `peak_cuda_bytes` is `null`),
`validation.svg` (simple dependency-free plot), and `best.pt` (only the trained
**head**'s `state_dict`, since the backbone is fixed and fully identified by
`config.json`'s recorded checkpoint hash/commit — there is no reason to duplicate
the ~84MB frozen weights into every checkpoint). `evaluate()` re-derives the
backbone from `config.json`'s recorded repo/weights and refuses to run if the
weights file's hash no longer matches what training used, or if the dataset has
changed since training (same fail-closed pattern as the baseline).

## Real vs. stubbed in tests

`ml/dinov2/tests/` never requires network access or real research data, per
project policy. What is real versus stubbed:

- **Real**: `preprocess()`'s normalization math, `grid_size()` validation, the
  missing-repo/missing-weights guard, the pinned-checkpoint-hash mismatch guard
  (`test_features.py`), the full `Patches` dataset (patch path containment,
  SHA-256 patch integrity check, ImageNet preprocessing), `DinoV2Regressor`'s
  forward pass and gradient isolation (backbone parameters never receive a
  gradient), the entire `train`/`evaluate` pipeline (training-only normalization,
  held-out `test`-split leakage guard, checkpoint/config/training-stats output,
  dataset-changed-since-training and backbone-mismatch guards), and the
  `--allow-fixture` guard, all exercised end-to-end against a synthetic fixture
  dataset built by `ml/aerial_features/fixture.py`.
- **Opportunistically real**: `test_features.py::test_real_pinned_checkpoint_loads_and_produces_expected_feature_shape`
  loads the actual pinned DINOv2 checkpoint from the local cache and runs a real
  forward pass, when that cache already exists on the machine running the tests
  (true on this project's desktop). It is **skipped**, not failed, on a machine
  without that local cache (e.g. a clean CI runner), since the task's constraints
  disallow requiring network access or the real ~84MB checkpoint in tests.
  When it does run, it confirms real DINOv2 weights load, are frozen
  (`requires_grad is False` on every parameter), and produce finite 384-d patch
  tokens of the expected grid shape.
- **Stubbed**: `StubBackbone` (`tests/stub_backbone.py`) replaces the real DINOv2
  network in most tests. It is a single random-weight strided convolution that
  matches only the interface `features.py` needs
  (`forward_features(x) -> {'x_norm_patchtokens': tensor}`) — it is not pretrained,
  not DINOv2, and never used outside `ml/dinov2/tests/`.

## Open items / what a human should verify before trusting this for the paper comparison

- No research training run has been executed. `train`/`evaluate` have only been run
  against `ml/aerial_features/fixture.py`'s synthetic fixture (`--allow-fixture`)
  and, opportunistically, a single real forward pass through the pinned checkpoint
  for shape/finiteness — never against `real` or `synthetic` domain
  `dataset.json` data, and no Mz/Momega accuracy numbers exist yet. See
  [research scope](../../docs/plans/RESEARCH_SCOPE.md) for the outstanding M1-M3 data
  prerequisites this depends on.
- The pinned weights SHA-256 (`b938bf1bc15cd2ec0feacfe3a1bb553fe8ea9ca46a7e1d8d00217f29aef60cd9`)
  and repo commit (`7764ea0f912e53c92e82eb78a2a1631e92725fc8`) were read directly off
  this desktop's existing `~/.cache/aerial_demo/` cache (originally populated for
  `scripts/aerial_demo/represent.py`). A human should independently confirm this
  hash against the official `dl.fbaipublicfiles.com` download and the upstream
  `MODEL_CARD.md` before treating it as verified provenance for a publication,
  and re-pin if the cache is ever repopulated from a different source.
- `--pixels` defaults to 224 (16x16=256 patch tokens); no particular resolution has
  been validated against the paper's own aerial-patch sizing. A human should confirm
  224 is the resolution actually intended for the paper comparison, or re-run with
  a different multiple of 14 if not.
- The head-budget matching rationale (matched depth/hidden widths, unmatched input
  width because it follows the frozen backbone's native 384-d feature) is a design
  choice made here, not a value handed down by D-015 — a human should confirm this
  reading of "matched regression-head budgets" is acceptable for the eventual paper
  comparison, or adjust `DinoV2Regressor.head`'s architecture if not.
- No feature caching: the frozen backbone's forward pass currently reruns for every
  patch on every epoch (correct, but not compute-optimal, since the same frozen
  features never change across epochs). Precomputing and caching pooled features
  once per split would substantially reduce CPU training time on larger datasets;
  this optimization was deliberately left out to keep the initial implementation
  simple and easy to verify, and is a reasonable follow-up before large-scale runs.
- DINOv3 (`ml/dinov3/`) remains untouched and unimplemented, as instructed; the two
  should share the same manifest/normalization/error-metric conventions when it is
  built, exactly as `ml/dinov2/regressor.py` reuses
  `ml.traversability.baseline.{load_manifest,normalization,errors,predictions}`
  rather than redefining them.

Active requirements: [research scope](../../docs/plans/RESEARCH_SCOPE.md).

## Added 2026-09-25

Two statements above are out of date:
- "No research training run has been executed": DINOv2 has since been trained and evaluated inside
  `scripts/loro_cv.py` on the simulated HERCULES/Cesium datasets of 2026-09-21 to 2026-09-24. All of
  those results are **null** (no model beats the constant predictor; DINOv2 is worse than the constant
  on MAE in round 2) — see [`docs/status/PROJECT_STATUS_2026-09-24.md`](../../docs/status/PROJECT_STATUS_2026-09-24.md).
  There is still no evidence about DINOv2 on real terrain.
- "DINOv3 remains untouched and unimplemented": `ml/dinov3/` is implemented (see its README).

Interpreter: the terminal's `python3` (`/home/holetown/ros2_env/bin/python3`) — the 2026-09-24 runs used it
(their `config.json` records numpy 2.2.6) and `tools/rae` uses it. `.venv-terrain/bin/python` also works. Tests: 10 passed on 2026-09-25 with
`PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 env -u PYTHONPATH .venv-terrain/bin/python -m pytest -q ml/dinov2/tests`
(run this folder on its own; see [tests/README.md](tests/README.md)).
