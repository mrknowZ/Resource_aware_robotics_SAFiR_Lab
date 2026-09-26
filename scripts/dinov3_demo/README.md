# scripts/dinov3_demo/ — frozen DINOv3 features on one UAV image (2026-09-15)

A one-image demonstration: load the frozen **DINOv3 ViT-S/16** (`facebook/dinov3-vits16-pretrain-lvd1689m`,
Hugging Face `transformers`), extract its spatial patch tokens from one drone image, and draw a PCA
colour map, an overlay and optional k-means groups. It does not train anything and produces no
terrain labels.

Status: **one-off demo**. Not part of the current pipeline. The evaluations use
`ml/dinov3/` through `scripts/loro_cv.py` instead.

The recorded run is not terrain evidence: `experiments/dinov3_uav_demo/audit.json` (2026-09-15) gives
status `partial_blocked` and describes the input frame as "near-uniform blue/sky frame".

## Contents

| File | What it does | Status | Interpreter |
|---|---|---|---|
| `extract_features.py` | `--image`, `--output` (both required), `--model`, `--device auto/cpu/cuda`, `--clusters N` (0 = none). Writes patch tokens, patch metadata, PCA images, a presentation figure and, with clusters, group images and labels. | one-off | `.venv-terrain` (needs `transformers`) |
| `run_pipeline.sh` | Checks that the interpreter and the image exist and that the output folder does **not** exist, then runs `extract_features.py --device cuda --clusters 6` with `env -u PYTHONPATH`. `PYTHON=...` overrides the interpreter. | one-off | bash |

## How to run

```bash
cd /home/holetown/resource_aware_exploration
bash scripts/dinov3_demo/run_pipeline.sh [IMAGE] [NEW_OUTPUT_DIR]
```

Defaults: `IMAGE = experiments/dinov3_uav_demo/input/uav_rgb.png`,
`NEW_OUTPUT_DIR = experiments/dinov3_uav_demo/results`. The default output folder already exists,
so the script refuses to run unless you give a new output folder.

## Inputs and outputs

- Input: one RGB image; the DINOv3 model from the local Hugging Face cache.
- Output (inside the new folder): `patch_tokens.npy`, `patch_metadata.json`, `dinov3_pca.png`,
  `dinov3_pca_overlay.png`, `dinov3_presentation_figure.png`, `dinov3_aerial_features.png`, and with
  `--clusters` `dinov3_visual_terrain_feature_groups.png` and `cluster_labels.npy`. Earlier outputs are in
  `experiments/dinov3_uav_demo/results_live/`.

## Related

- [`../README.md`](../README.md) — index of all scripts.
- [`../../ml/dinov3/README.md`](../../ml/dinov3/README.md) — the DINOv3 adapter used by the evaluations.
- [`../aerial_demo/README.md`](../aerial_demo/README.md) — the DINOv2 counterpart.
