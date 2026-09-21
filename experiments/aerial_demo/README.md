# DINOv2 visual terrain representation

Status: **PARTIAL — software verified; live UAV image still missing.**

The existing ROS bridge advertises `/drone/camera/downward/image_raw`, with one reliable publisher. No message arrived in the 15-second audit or subsequent 45-second capture. Width/height remain unverified; bridge source assigns frame `Drone1`. Unreal Editor is open, but the latest log records Play teardown and neither AirSim RPC port 41451/41452 was listening. Existing spawn, GPU, bridge, Nav2 and controller configurations were not changed by this demo work.

## Run after resuming the existing simulation

From the repository root, with the existing ROS domain/network environment:

```bash
bash scripts/aerial_demo/run_demo.sh
```

This subscribes for one image (60-second timeout), then runs offline CPU inference. It sends no robot commands. An existing captured image is reused; existing embeddings are protected from overwrite. To run a different experiment, invoke the two Python scripts with new output paths. A successful capture writes `input/uav_rgb.png` and `input/metadata.json` with ROS timestamp, topic, frame, dimensions, encoding and SHA-256. Inspect the saved image to confirm that the downward camera actually sees useful terrain.

Expected **after successful live capture**:

- `features/embeddings.npy`: one 384-dimensional embedding per contextual 14×14 ViT token.
- `features/patches.json`: patch IDs, grid indices and original-image pixel bounding boxes.
- `features/representation.npz`: PCA transformation and K-means labels/centers.
- `dino_pca.png`, `dino_groups.png`: visual feature representations, not terrain labels.
- `features/synthetic_cost.npy`, `synthetic_cost_map.png`: arbitrary group-ID-to-cost mapping.
- `synthetic_path.json`, `synthetic_path_overlay.png`: image-grid A*, without collision or metric-map validation.
- `presentation.png`, `presentation.pdf`, `presentation_summary.md`, `run.json`.

The single figure uses a 2×2 layout: original RGB, DINO visual groups, synthetic costs, illustrative path. Costs are **SYNTHETIC / MANUALLY ASSIGNED FOR PIPELINE VALIDATION**. Zero means assigned preferred/easy and one assigned undesirable/difficult; these meanings do not come from DINO or labels.

## Model and dependencies

Frozen pretrained `dinov2_vits14`, CPU, evaluation/inference mode, no fine-tuning. Official source: https://github.com/facebookresearch/dinov2 at `7764ea0f912e53c92e82eb78a2a1631e92725fc8`.

Weights: https://dl.fbaipublicfiles.com/dinov2/dinov2_vits14/dinov2_vits14_pretrain.pth (84.1 MiB), SHA-256 `b938bf1bc15cd2ec0feacfe3a1bb553fe8ea9ca46a7e1d8d00217f29aef60cd9`. Source and weights are cached under `~/.cache/aerial_demo/`, outside Git. No system package, CUDA/nvcc or GPU configuration change was needed.

Capture uses ROS 2 Humble `/usr/bin/python3` with rclpy, sensor_msgs, NumPy and Pillow. Inference uses the existing `.venv-terrain/bin/python`: PyTorch 2.10.0+cu128 (CPU execution despite wheel name), NumPy 1.21.5, Pillow 9.0.1. No sklearn needed. Process-local xFormers disable and two CPU threads keep execution CPU-only. The scripts do not install dependencies automatically. A different computer must provide equivalent dependencies and the pinned source/weights.

## Checks and limitations

Six helper tests cover padded BGR decoding, malformed payload rejection, reproducible grouping, A* avoiding expensive cells, invalid costs and constant-feature PCA. A full smoke run on an explicitly synthetic geometric image produced 925×384 finite embeddings and valid figures. That fixture remains in `/tmp/aerial_demo_software_smoke/`; it is **not UAV evidence**. See `software_smoke.json` for machine-readable evidence.

```bash
env -u PYTHONPATH .venv-terrain/bin/python -m pytest -q scripts/aerial_demo/tests
```

No colcon rebuild is necessary for these standalone scripts. Actual camera capture and the presentation on live UAV pixels remain pending. No ground-truth traversability accuracy, metric path length, area coverage, energy or mission success was measured; CPU/GPU/RAM/temperature utilization was not sampled. Visual similarity is NOT traversability. Calibration and sparse Husky observations are needed before learning a traversability prior. ROS bridge timestamps are not validated camera exposure timestamps.

CURRENT PIPELINE: UAV → RGB → DINOv2 → terrain features → [future sparse Husky labels] → traversability prior → planner.

NEXT: Resume existing simulation Play mode and run the capture/demo command. After the visual demonstration, associate sparse Husky traversability observations spatially with aerial features.
