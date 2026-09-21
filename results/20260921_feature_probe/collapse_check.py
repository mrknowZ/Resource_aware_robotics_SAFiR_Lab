#!/usr/bin/env python3
"""Feature-collapse diagnostic (task step 4): are the frozen DINO embeddings of the
167 near-textureless 64x64 patches nearly collapsed to a point, and is that
collapse a property of DINO in general or specific to this imagery?

Three image sets, same feature-extraction pipeline for all:
  1. original_patches      -- the 167 dataset patches, as extracted already.
  2. colour_shifted        -- the same 167 patches, each given a strong synthetic
                               colour shift (random per-channel gain/bias + a random
                               channel permutation). Same spatial/luminance content,
                               deliberately large *appearance* diversity injected --
                               tests whether DINO features are simply insensitive to
                               color range, or genuinely collapse for any input drawn
                               from this spatial distribution.
  3. diverse_real_crops    -- 64x64 crops taken from other, unrelated Cesium capture
                               frames already in this repo: the 8 full 1280x1280
                               nadir/oblique frames under
                               results/20260921_homography_alignment_check/ (read-only,
                               same rendering pipeline but much more scene variety --
                               roads, buildings, shadows, vegetation edges) plus the two
                               1920x1080 Sherbrooke aerial/oblique screenshots under
                               docs/diagrams/cesium_step3/. This is the "ordinary
                               photograph" sanity baseline, entirely offline (no network
                               fetch), so the collapse numbers below are interpretable
                               against real scene diversity rather than free-floating.

For each set x each frozen feature (dino2_cls, dino2_mean, dino3_cls, dino3_mean):
  - top-5 PCA cumulative explained-variance ratio
  - mean (and std) pairwise cosine similarity across all pairs

Read-only against results/, experiments/, ml/, scripts/. Writes only under
results/20260921_feature_probe/.
"""
import json
import sys
from pathlib import Path

import numpy as np
import torch
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[1]
sys.path.insert(0, str(REPO_ROOT))

from ml.dinov2 import features as v2f  # noqa: E402
from ml.dinov3 import features as v3f  # noqa: E402

DATASET = REPO_ROOT / 'results/20260921_dataset_rebuild_corrected/dataset/dataset.json'
FRAME_DIR = REPO_ROOT / 'results/20260921_homography_alignment_check'
SHERBROOKE = [REPO_ROOT / 'docs/diagrams/cesium_step3/sherbrooke_01_aerial.png',
              REPO_ROOT / 'docs/diagrams/cesium_step3/sherbrooke_02_oblique.png']
OUT = HERE
PIXELS = 224
DEVICE = 'cuda' if torch.cuda.is_available() else 'cpu'
RNG = np.random.default_rng(0)


def load_original_patch_arrays():
    data = json.loads(DATASET.read_text())
    base = DATASET.parent
    arrs = []
    for r in data['samples']:
        a = np.asarray(Image.open(base / r['image']).convert('RGB'), dtype=np.float64) / 255.0
        arrs.append(a)
    return arrs


def colour_shift(a01):
    """Strong synthetic colour shift: random per-channel gain+bias, random channel
    permutation. Same 64x64 spatial/luminance pattern, deliberately altered colour."""
    perm = RNG.permutation(3)
    a = a01[..., perm]
    gain = RNG.uniform(0.4, 1.8, size=3)
    bias = RNG.uniform(-0.25, 0.25, size=3)
    a = a * gain + bias
    return np.clip(a, 0.0, 1.0)


def crop_grid(im01, size=64, stride=160):
    """Non-overlapping-ish grid of size x size crops from a larger image array."""
    H, W = im01.shape[:2]
    out = []
    for y in range(0, H - size + 1, stride):
        for x in range(0, W - size + 1, stride):
            out.append(im01[y:y + size, x:x + size])
    return out


def load_diverse_real_crops(n_target=167):
    sources = sorted(FRAME_DIR.glob('frame_*.png')) + SHERBROOKE
    crops = []
    for p in sources:
        im = Image.open(p).convert('RGB')
        a = np.asarray(im, dtype=np.float64) / 255.0
        crops.extend(crop_grid(a, size=64, stride=160))
    crops = np.array(crops)
    idx = RNG.choice(len(crops), size=min(n_target, len(crops)), replace=False)
    return [crops[i] for i in idx], len(sources), len(crops)


def extract_dino_features(images01, net2, net3):
    n = len(images01)
    dino2_cls = np.zeros((n, v2f.FEATURE_DIM), dtype=np.float32)
    dino2_mean = np.zeros((n, v2f.FEATURE_DIM), dtype=np.float32)
    dino3_cls = np.zeros((n, v3f.FEATURE_DIM), dtype=np.float32)
    dino3_mean = np.zeros((n, v3f.FEATURE_DIM), dtype=np.float32)
    batch = 16
    with torch.no_grad():
        for start in range(0, n, batch):
            chunk = images01[start:start + batch]
            x2 = torch.stack([v2f.preprocess(
                np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((PIXELS, PIXELS), Image.BILINEAR)),
                PIXELS) for a in chunk]).to(DEVICE)
            x3 = torch.stack([v3f.preprocess(
                np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((PIXELS, PIXELS), Image.BILINEAR)),
                PIXELS) for a in chunk]).to(DEVICE)
            out2 = net2.forward_features(x2)
            dino2_cls[start:start + len(chunk)] = out2['x_norm_clstoken'].cpu().numpy()
            dino2_mean[start:start + len(chunk)] = out2['x_norm_patchtokens'].mean(dim=1).cpu().numpy()
            out3 = net3(pixel_values=x3)
            last3 = out3.last_hidden_state
            reg3 = int(getattr(net3.config, 'num_register_tokens', 0))
            dino3_cls[start:start + len(chunk)] = last3[:, 0].cpu().numpy()
            dino3_mean[start:start + len(chunk)] = last3[:, 1 + reg3:].mean(dim=1).cpu().numpy()
    return {'dino2_cls': dino2_cls, 'dino2_mean': dino2_mean,
            'dino3_cls': dino3_cls, 'dino3_mean': dino3_mean}


def pca_top5(X):
    Xc = X.astype(np.float64) - X.astype(np.float64).mean(0)
    _, S, _ = np.linalg.svd(Xc, full_matrices=False)
    var = S ** 2 / max(len(X) - 1, 1)
    total = var.sum()
    if total <= 0:
        return [0.0] * 5, 0.0
    k = min(5, len(var))
    ratio = (var[:k] / total).tolist() + [0.0] * (5 - k)
    return ratio, float(sum(ratio))


def mean_pairwise_cosine(X):
    Xf = X.astype(np.float64)
    norm = np.linalg.norm(Xf, axis=1, keepdims=True)
    norm = np.where(norm == 0, 1.0, norm)
    Xn = Xf / norm
    C = Xn @ Xn.T
    n = len(X)
    iu = np.triu_indices(n, k=1)
    vals = C[iu]
    return float(vals.mean()), float(vals.std())


def summarize(name, feats):
    out = {}
    for fname, X in feats.items():
        ratio, cum5 = pca_top5(X)
        cos_mean, cos_std = mean_pairwise_cosine(X)
        out[fname] = {'n': len(X), 'dim': X.shape[1], 'pc_explained_ratio_top5': ratio,
                      'pc_cumulative_top5': cum5, 'mean_pairwise_cosine': cos_mean,
                      'std_pairwise_cosine': cos_std}
        print(f"  [{name:<20}] {fname:<12} n={len(X):<4} dim={X.shape[1]:<4} "
              f"top5_PCA_var={cum5:.3f}  mean_cos={cos_mean:.4f}+-{cos_std:.4f}")
    return out


def main():
    print('loading DINOv2/DINOv3 backbones...')
    net2 = v2f.load_backbone().to(DEVICE)
    net3 = v3f.load_backbone().to(DEVICE)

    results = {}

    print('\n--- set 1: original_patches (167 dataset patches, cached features) ---')
    orig = {
        'dino2_cls': np.load(OUT / 'features/dino2_cls.npy'),
        'dino2_mean': np.load(OUT / 'features/dino2_mean.npy'),
        'dino3_cls': np.load(OUT / 'features/dino3_cls.npy'),
        'dino3_mean': np.load(OUT / 'features/dino3_mean.npy'),
    }
    results['original_patches'] = summarize('original_patches', orig)

    print('\n--- set 2: colour_shifted (same 167 patches, strong synthetic colour shift) ---')
    orig_arrays = load_original_patch_arrays()
    shifted = [colour_shift(a) for a in orig_arrays]
    shifted_feats = extract_dino_features(shifted, net2, net3)
    results['colour_shifted_same_patches'] = summarize('colour_shifted', shifted_feats)

    print('\n--- set 3: diverse_real_crops (crops from unrelated full-frame Cesium captures) ---')
    crops, n_sources, n_total_crops = load_diverse_real_crops(n_target=167)
    print(f'  drew {len(crops)} crops from {n_sources} source images ({n_total_crops} candidate crops)')
    diverse_feats = extract_dino_features(crops, net2, net3)
    results['diverse_real_crops'] = summarize('diverse_real_crops', diverse_feats)
    results['diverse_real_crops_meta'] = {'n_source_images': n_sources, 'n_candidate_crops': n_total_crops}

    (OUT / 'collapse_results.json').write_text(json.dumps(results, indent=2) + '\n')
    print(f"\nwrote {OUT / 'collapse_results.json'}")


if __name__ == '__main__':
    main()
