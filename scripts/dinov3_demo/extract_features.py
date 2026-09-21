#!/usr/bin/env python3
"""Extract frozen official DINOv3 spatial tokens and PCA visualizations."""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw


DEFAULT_MODEL = "facebook/dinov3-vits16-pretrain-lvd1689m"


def pca_rgb(features):
    centered = features - features.mean(axis=0, keepdims=True)
    _, _, vh = np.linalg.svd(centered, full_matrices=False)
    projected = centered @ vh[:3].T
    lo = projected.min(axis=0)
    hi = projected.max(axis=0)
    scaled = (projected - lo) / np.maximum(hi - lo, 1e-8)
    return np.uint8(np.clip(scaled.reshape(-1, 3) * 255.0, 0, 255))


def kmeans(features, count, iterations=30, seed=42):
    rng = np.random.default_rng(seed)
    centers = features[rng.choice(len(features), count, replace=False)].copy()
    for _ in range(iterations):
        distances = ((features[:, None, :] - centers[None, :, :]) ** 2).sum(axis=2)
        labels = distances.argmin(axis=1)
        updated = np.array([
            features[labels == i].mean(axis=0) if np.any(labels == i) else centers[i]
            for i in range(count)
        ])
        if np.allclose(updated, centers):
            break
        centers = updated
    return labels, centers


def make_grid(rgb, values, rows, cols):
    image = Image.fromarray(values.reshape(rows, cols, 3), mode="RGB")
    return image.resize(rgb.size, Image.Resampling.NEAREST)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--image", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--device", choices=["auto", "cpu", "cuda"], default="auto")
    parser.add_argument("--clusters", type=int, default=0)
    args = parser.parse_args()

    import torch
    from transformers import AutoImageProcessor, AutoModel

    if not args.image.is_file():
        raise SystemExit(f"Input image not found: {args.image}")
    args.output.mkdir(parents=True, exist_ok=False)
    rgb = Image.open(args.image).convert("RGB")
    device = "cuda" if args.device == "auto" and torch.cuda.is_available() else args.device
    if device == "auto":
        device = "cpu"
    if device == "cuda" and not torch.cuda.is_available():
        raise SystemExit("CUDA requested but torch.cuda.is_available() is false")

    processor = AutoImageProcessor.from_pretrained(args.model)
    model = AutoModel.from_pretrained(args.model).to(device).eval()
    with torch.inference_mode():
        inputs = processor(images=rgb, return_tensors="pt")
        inputs = {key: value.to(device) for key, value in inputs.items()}
        output = model(**inputs)

    tokens = output.last_hidden_state[0]
    config = model.config
    patch_size = int(getattr(config, "patch_size", 16))
    register_count = int(getattr(config, "num_register_tokens", 0))
    patch_tokens = tokens[1 + register_count:].detach().cpu().numpy().astype(np.float32)
    patch_count = patch_tokens.shape[0]
    grid = int(round(patch_count ** 0.5))
    if grid * grid != patch_count:
        raise RuntimeError(f"Expected square patch grid, got {patch_count} tokens")

    height, width = rgb.height, rgb.width
    rows = []
    for token_id in range(patch_count):
        row, col = divmod(token_id, grid)
        rows.append({
            "token_id": token_id,
            "row": row,
            "column": col,
            "pixel_bbox_xyxy": [
                int(round(col * width / grid)), int(round(row * height / grid)),
                int(round((col + 1) * width / grid)), int(round((row + 1) * height / grid)),
            ],
        })

    np.save(args.output / "patch_tokens.npy", patch_tokens)
    (args.output / "patch_metadata.json").write_text(json.dumps({
        "model": args.model,
        "weight_source": args.model,
        "device": device,
        "input_size_px": [width, height],
        "processor": repr(processor),
        "patch_size_px": patch_size,
        "grid_shape": [grid, grid],
        "embedding_dimension": int(patch_tokens.shape[1]),
        "register_tokens_excluded": register_count,
        "tokens": rows,
    }, indent=2) + "\n")

    pca_values = pca_rgb(patch_tokens)
    pca_image = make_grid(rgb, pca_values, grid, grid)
    pca_image.save(args.output / "dinov3_pca.png")
    overlay = Image.blend(rgb, pca_image, 0.5)
    overlay.save(args.output / "dinov3_pca_overlay.png")

    figure = Image.new("RGB", (width * 2, height), "white")
    figure.paste(rgb, (0, 0))
    figure.paste(pca_image, (width, 0))
    draw = ImageDraw.Draw(figure)
    draw.rectangle((0, 0, width - 1, 36), fill="black")
    draw.rectangle((width, 0, width * 2 - 1, 36), fill="black")
    draw.text((16, 10), "UAV RGB", fill="white")
    draw.text((width + 16, 10), "DINOv3 PCA spatial features", fill="white")
    figure.save(args.output / "dinov3_presentation_figure.png")
    figure.save(args.output / "dinov3_aerial_features.png")

    if args.clusters:
        labels, _ = kmeans(patch_tokens, args.clusters)
        colors = np.array([
            [230, 80, 70], [70, 150, 230], [80, 190, 120], [230, 180, 60],
            [170, 90, 210], [60, 190, 190], [220, 110, 160], [140, 140, 80],
        ], dtype=np.uint8)
        group_values = colors[labels % len(colors)]
        make_grid(rgb, group_values, grid, grid).save(args.output / "dinov3_visual_terrain_feature_groups.png")
        np.save(args.output / "cluster_labels.npy", labels)

    print(json.dumps({
        "model": args.model,
        "device": device,
        "device_name": torch.cuda.get_device_name(0) if device == "cuda" else "CPU",
        "input_size_px": [width, height],
        "patch_grid": [grid, grid],
        "patch_shape": list(patch_tokens.shape),
        "outputs": sorted(path.name for path in args.output.iterdir()),
    }))


if __name__ == "__main__":
    main()
