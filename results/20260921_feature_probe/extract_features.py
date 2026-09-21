#!/usr/bin/env python3
"""Extract frozen DINOv2 / DINOv3 features (CLS + mean-pooled patch tokens) plus two
controls (7 colour features, raw downsampled pixels) for every sample in
results/20260921_dataset_rebuild_corrected/dataset/dataset.json.

Read-only against the dataset; writes only under results/20260921_feature_probe/.
Reuses the existing backbone-loading code in ml/dinov2/features.py and
ml/dinov3/features.py (same cached weights, same preprocessing) rather than
reimplementing loading.

Run once; caches everything to .npy under features/. ~1-2 min on GPU for 167 images.
"""
import json
import sys
from pathlib import Path

import numpy as np
import torch
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))

from ml.dinov2 import features as v2f
from ml.dinov3 import features as v3f

DATASET = REPO_ROOT / 'results/20260921_dataset_rebuild_corrected/dataset/dataset.json'
OUT = Path(__file__).resolve().parent / 'features'
DEVICE = 'cuda' if torch.cuda.is_available() else 'cpu'
PIXELS = 224  # multiple of both 14 (v2) and 16 (v3) stride


def colour_features(a01):
    """a01: (H,W,3) float64 in [0,1]. Same 7 features as scripts/colour_ridge_baseline.py."""
    r, g, b = a01[..., 0].mean(), a01[..., 1].mean(), a01[..., 2].mean()
    grey = a01.mean(axis=2)
    return np.array([r, g, b, g - (r + b) / 2.0, (r + g + b) / 3.0,
                     max(r, g, b) - min(r, g, b), grey.std()])


def raw_pixel_features(a01, size=8):
    """Downsample to size x size x 3 via PIL area resize, flatten. 8x8x3 = 192 dims."""
    im = Image.fromarray((a01 * 255).astype(np.uint8)).resize((size, size), Image.BILINEAR)
    return (np.asarray(im, dtype=np.float64) / 255.0).reshape(-1)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    data = json.loads(DATASET.read_text())
    samples = data['samples']
    base = DATASET.parent
    n = len(samples)
    print(f'{n} samples')

    print('loading DINOv2 backbone...')
    net2 = v2f.load_backbone().to(DEVICE)
    print('loading DINOv3 backbone...')
    net3 = v3f.load_backbone().to(DEVICE)

    dino2_cls = np.zeros((n, v2f.FEATURE_DIM), dtype=np.float32)
    dino2_mean = np.zeros((n, v2f.FEATURE_DIM), dtype=np.float32)
    dino3_cls = np.zeros((n, v3f.FEATURE_DIM), dtype=np.float32)
    dino3_mean = np.zeros((n, v3f.FEATURE_DIM), dtype=np.float32)
    colour = np.zeros((n, 7), dtype=np.float64)
    raw_pix = np.zeros((n, 8 * 8 * 3), dtype=np.float64)
    Mz = np.zeros(n, dtype=np.float64)
    Momega = np.zeros(n, dtype=np.float64)
    run_id = []
    split = []
    patch_id = []
    greenness = np.zeros(n, dtype=np.float64)

    batch = 16
    with torch.no_grad():
        for start in range(0, n, batch):
            chunk = samples[start:start + batch]
            imgs01 = []
            for r in chunk:
                path = base / r['image']
                a = np.asarray(Image.open(path).convert('RGB'), dtype=np.float64) / 255.0
                imgs01.append(a)
                i = start + len(imgs01) - 1
                colour[i] = colour_features(a)
                raw_pix[i] = raw_pixel_features(a)
                Mz[i] = float(r['Mz'])
                Momega[i] = float(r['Momega'])
                run_id.append(r['run_id']); split.append(r['split']); patch_id.append(r['patch_id'])
                greenness[i] = colour[i][3]  # greenness is feature index 3

            # resize to PIXELS for each backbone's own preprocessing
            x2 = torch.stack([v2f.preprocess(
                np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((PIXELS, PIXELS), Image.BILINEAR)),
                PIXELS) for a in imgs01]).to(DEVICE)
            x3 = torch.stack([v3f.preprocess(
                np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((PIXELS, PIXELS), Image.BILINEAR)),
                PIXELS) for a in imgs01]).to(DEVICE)

            out2 = net2.forward_features(x2)
            cls2 = out2['x_norm_clstoken'].cpu().numpy()
            mean2 = out2['x_norm_patchtokens'].mean(dim=1).cpu().numpy()
            dino2_cls[start:start + len(chunk)] = cls2
            dino2_mean[start:start + len(chunk)] = mean2

            out3 = net3(pixel_values=x3)
            last3 = out3.last_hidden_state
            reg3 = int(getattr(net3.config, 'num_register_tokens', 0))
            cls3 = last3[:, 0].cpu().numpy()
            mean3 = last3[:, 1 + reg3:].mean(dim=1).cpu().numpy()
            dino3_cls[start:start + len(chunk)] = cls3
            dino3_mean[start:start + len(chunk)] = mean3

            print(f'  {start + len(chunk)}/{n}', end='\r')
    print()

    np.save(OUT / 'dino2_cls.npy', dino2_cls)
    np.save(OUT / 'dino2_mean.npy', dino2_mean)
    np.save(OUT / 'dino3_cls.npy', dino3_cls)
    np.save(OUT / 'dino3_mean.npy', dino3_mean)
    np.save(OUT / 'colour7.npy', colour)
    np.save(OUT / 'raw_pixels192.npy', raw_pix)
    np.save(OUT / 'Mz.npy', Mz)
    np.save(OUT / 'Momega.npy', Momega)
    np.save(OUT / 'greenness.npy', greenness)
    np.save(OUT / 'run_id.npy', np.array(run_id))
    np.save(OUT / 'split.npy', np.array(split))
    np.save(OUT / 'patch_id.npy', np.array(patch_id))

    meta = {
        'n': n,
        'dino2_dim': v2f.FEATURE_DIM,
        'dino3_dim': v3f.FEATURE_DIM,
        'colour_dim': 7,
        'raw_pixel_dim': 8 * 8 * 3,
        'pixels_input_to_backbone': PIXELS,
        'dinov2_variant': v2f.VARIANT,
        'dinov3_model': v3f.DEFAULT_MODEL,
        'device': DEVICE,
        'n_runs': len(set(run_id)),
    }
    (OUT / 'meta.json').write_text(json.dumps(meta, indent=2) + '\n')
    print(json.dumps(meta, indent=2))


if __name__ == '__main__':
    main()
