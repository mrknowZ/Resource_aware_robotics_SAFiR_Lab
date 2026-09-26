# scripts/aerial_demo/ — one-frame DINOv2 demo (2026-09-14)

A small demonstration from before the capture pipeline existed. It grabs **one** downward drone
image from ROS, runs a **frozen DINOv2 ViT-S/14** on the CPU, and draws a PCA colour map and k-means
groups of the patch tokens. It then makes an **explicitly synthetic** cost map and an A* path over it.
The synthetic cost is illustration only: it is not a terrain label and not a research result.

Status: **one-off demo**. Not part of the current pipeline. It relies on the old ROS bridge
(`/drone/camera/downward/image_raw`), which the current direct-RPC pipeline does not use.

One side effect still matters: `represent.py` populated the DINOv2 cache that `ml/dinov2/features.py`
now loads (`~/.cache/aerial_demo/dinov2` and `~/.cache/aerial_demo/dinov2_vits14_pretrain.pth`). Do not
delete that cache.

## Contents

| File | What it does | Status | Interpreter |
|---|---|---|---|
| `capture_rgb.py` | Subscribes to one ROS `sensor_msgs/Image` (default `/drone/camera/downward/image_raw`, 60 s timeout), decodes it to RGB and saves it with metadata (time stamp, topic, frame, size, encoding, SHA-256). No publishers, no service calls. | one-off | system python3 with ROS sourced |
| `represent.py` | Frozen DINOv2 tokens → PCA image, k-means groups, synthetic cost, A* path, a one-page presentation. Needs `--repo` and `--weights` (the local DINOv2 clone and checkpoint). Refuses to overwrite existing embeddings. | one-off | `.venv-terrain` |
| `run_demo.sh` | Runs `capture_rgb.py` if no input image exists, then `represent.py` with the cache paths, `env -u PYTHONPATH`, 2 CPU threads. | one-off | bash |
| `tests/` | Tests of the helper functions. See [tests/README.md](tests/README.md). | test (6 pass) | system python3 |

## How to run

```bash
cd /home/holetown/resource_aware_exploration
bash scripts/aerial_demo/run_demo.sh
```

This needs the old ROS bridge publishing the camera topic. With an image already at
`experiments/aerial_demo/input/uav_rgb.png` (there is one), only the offline part runs — and it stops with
"Features already exist" because `experiments/aerial_demo/features/embeddings.npy` exists. For a new run, call
`represent.py` yourself with `--output <new folder>` (and `--input`, `--repo`, `--weights`).

## Inputs and outputs

- Input: one ROS image, or `experiments/aerial_demo/input/uav_rgb.png`.
- Output: `experiments/aerial_demo/` — `dino_pca.png`, `dino_groups.png`, `features/embeddings.npy`,
  `features/patches.json`, `synthetic_cost_map.png`, `synthetic_path*.{png,json}`, `presentation.{png,pdf}`,
  `presentation_summary.md`, `run.json`.
- What the recorded run means: read `experiments/aerial_demo/README.md` (it records the status as
  partial, with the live UAV image missing at the time).

## Related

- [`../README.md`](../README.md) — index of all scripts.
- [`../../ml/dinov2/README.md`](../../ml/dinov2/README.md) — the DINOv2 adapter used by the evaluations.
- [`../dinov3_demo/README.md`](../dinov3_demo/README.md) — the DINOv3 counterpart.
