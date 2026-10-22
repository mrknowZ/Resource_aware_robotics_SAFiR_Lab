# ML workspace (ROS-free)

Python code for *Resource-Aware Off-Road Robotic Exploration Using Aerial Traversability Priors*. The predictor's
inputs and outputs are fixed by D-018 (`../docs/field/PAPER_INPUTS_OUTPUTS.md`):
- **inputs:** UAV aerial view; robot and sensors (fixed); trajectory reference (x, ẋ);
- **outputs:** time, energy use with remaining battery, discovered area, traversability (IMU, Δv), risk (LiDAR
  d_min, gyro tip-over).

| Folder | Role in the contract |
|---|---|
| `exploration/` | the explorer: predicted outputs along candidate paths (`planner.py`), frontier choice B1/B3/B4, LiDAR map, online correction |
| `energy/` | output 2: drive power and battery models (Husky A200, Jackal); modelled in simulation |
| `trajectory/` | geometric outcome prediction along a path |
| `aerial_features/`, `dinov2/`, `dinov3/`, `traversability/` | input 1 → image features and the aerial terrain prior (paper reproduction, R0) |
| `terrain_costs/` | IMU label maths: vibration Mz (output 4) and gyro Mω (output 5, tip-over) |
| `costmap/` | cost maps, feasibility gate, multi-objective route scoring |
| `data_readiness/` | bag and data audits |

Keep maths, data and model code independent of ROS. Record dependencies before adding them. Tests and fixture
smoke runs are not research evaluation, and folder names do not establish trained capabilities.

## Added 2026-09-25

The two paragraphs above date from 2026-09-14 and are partly stale: DINOv2 **and** DINOv3 adapters are
implemented, and the energy/JAFAR directories they mention do not exist. This section is the current
index. Sources: [`docs/audit/REPO_AUDIT_2026-09-25.md`](../docs/audit/REPO_AUDIT_2026-09-25.md) §5 and the
code.

### What this folder is

Plain-Python machine-learning code with no ROS dependency: label maths, the patch/label dataset builder,
the capture importer, and the three image models compared in this project (ResNet18, frozen DINOv2,
frozen DINOv3). `ml/` has no `__init__.py` and no `setup.py`; every module is run **from the repository
root** as `python -m ml.<package>.<module>`.

### Packages

| Package | What it does | Status | Interpreter | Tests |
|---|---|---|---|---|
| [`terrain_costs/`](terrain_costs/README.md) | Mz and Momega labels: numpy Welch PSD, band power, Gaussian smoothing | current | any | 23 pass (`test_labels.py`, in the package folder) |
| [`aerial_features/`](aerial_features/README.md) | `pipeline.py` builds patches and labels (`dataset.json`); `hercules_import.py` converts a HERCULES capture into poses, IMU and homographies; fixtures for tests | current | S, T or P | 24 pass ([tests/](aerial_features/tests/README.md)) |
| [`data_readiness/`](data_readiness/README.md) | Read-only SQLite rosbag inventory; also provides `sha256`, imported by the pipeline and all trainers | current (as a dependency) | S (rclpy imported lazily) | 3 pass ([tests/](data_readiness/tests/README.md)) |
| [`traversability/`](traversability/README.md) | ResNet18 regressor and the constant baseline; `train` / `evaluate` CLI | current | P (2026-09-24 runs) or T | 3 pass ([tests/](traversability/tests/README.md)) |
| [`dinov2/`](dinov2/README.md) | Frozen DINOv2 ViT-S/14 from a local hub clone and a hash-pinned checkpoint, plus an MLP head | current | P (2026-09-24 runs) or T | 10 pass ([tests/](dinov2/tests/README.md)) |
| [`dinov3/`](dinov3/README.md) | Frozen DINOv3 ViT-S/16 through Hugging Face `transformers`, plus an MLP head | current | **P or T only** (`transformers`); P for the 2026-09-24 runs | 8 pass ([tests/](dinov3/tests/README.md)) |
| [`costmap/`](costmap/README.md) | Cost maps from overlapping patch predictions (paper's per-pixel averaging) and an 8-connected Dijkstra planner; frame↔world homography for nadir frames | current (2026-09-30) | any (numpy) | 9 pass (`test_costmap.py`, in the package folder) |
| `requirements-terrain.txt` | Pinned versions from 2026-09-14 | **stale** (A14): lacks `transformers`; the venv has Pillow 12.3, not 9.0.1 | — | — |

Interpreter codes: **S** = `/usr/bin/python3`, **T** = `.venv-terrain/bin/python`, **P** = the terminal's
`python3` (`~/ros2_env`, activated by `~/.bashrc`). See [`scripts/README.md`](../scripts/README.md#interpreters).
The 2026-09-24 datasets and evaluations ran under P (their `config.json` files record numpy 2.2.6, which
only P has among the interpreters with torch); `tools/rae` also uses P (override: `RAE_ML_PYTHON`). T is
the one for plotting (matplotlib).

### How it is used

Normally you do not call these modules directly. `scripts/build_route_dataset.py` runs
`ml.aerial_features.pipeline`, and `scripts/loro_cv.py` runs the three model CLIs once per fold and seed:

```bash
cd /home/holetown/resource_aware_exploration
python3 scripts/loro_cv.py datasets/<name>/dataset/dataset.json results/<date>_<name>_eval \
    --seeds 0 1 2 --resnet-weights models/pretrained/resnet18_imagenet1k_v1.pth --ridge
```

Direct use of one model, for example DINOv3 (`python3` = `~/ros2_env`, as above):

```bash
python3 -m ml.dinov3.regressor train    <dataset.json> <new_run_dir> --metric Mz --device cuda
python3 -m ml.dinov3.regressor evaluate <dataset.json> <new_eval_dir> --checkpoint <new_run_dir>/best.pt
```

### Tests

Run each test folder **on its own**: `ml/dinov2/tests` and `ml/dinov3/tests` have the same file names and
no `__init__.py`, so collecting them together fails (A20).

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 /usr/bin/python3 -m pytest -q ml/aerial_features/tests ml/terrain_costs ml/data_readiness/tests
for d in ml/dinov2/tests ml/dinov3/tests ml/traversability/tests; do
  PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 env -u PYTHONPATH .venv-terrain/bin/python -m pytest -q "$d"; done
```

On 2026-09-25: 50 passed (first line), then 10, 8 and 3 passed.

### What has been run on real or simulated data

All models have been evaluated on simulated HERCULES/Cesium datasets (2026-09-21 to 2026-09-24). **Every
result so far is null**: no model beats the constant predictor, and DINOv2/DINOv3 are worse than the
constant on MAE in round 2 ([`docs/status/PROJECT_STATUS_2026-09-24.md`](../docs/status/PROJECT_STATUS_2026-09-24.md),
`results/20260924_round2_eval_by_run/`). This says the simulator's roughness is not tied to what the
ground looks like; it does not show that any model is better or worse in general.

### Inputs and outputs

- Input: `dataset.json` plus `patches/` from `ml.aerial_features.pipeline` (built into `datasets/<name>/dataset/`).
- Output: training/evaluation folders chosen by the caller; `loro_cv.py` puts them in `results/<name>/fold_*`.
  Checkpoints (`*.pt`) are git-ignored. Pretrained ResNet18 weights: `models/pretrained/`.

### Related

- [`docs/CODEBASE_MAP.md`](../docs/CODEBASE_MAP.md) — pipeline map.
- [`docs/knowledge_base/data_pipeline.md`](../docs/knowledge_base/data_pipeline.md) and
  [`evaluation.md`](../docs/knowledge_base/evaluation.md) — solved problems in this code.
- [`docs/plans/RESEARCH_SCOPE.md`](../docs/plans/RESEARCH_SCOPE.md) — scope.

## Current additions — 2026-10-16

[exploration/](exploration/README.md), [energy/](energy/README.md), and [trajectory/](trajectory/README.md) now exist. The dated statements above are historical. See [current status](../docs/audit/REPOSITORY_STATUS_2026-10-16.md) for limits; code availability is not a milestone pass.
