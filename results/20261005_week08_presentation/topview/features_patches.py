#!/usr/bin/env python3
"""DINOv3 features extracted from the held-out-track top view the way the models use them: the top view is cut into
1.5 m patches (64 px, the training resolution) every 0.75 m; each patch -> 224 px -> frozen DINOv3 ViT-S/16 ->
mean-pooled 384-d feature (ml/dinov3/features.py, as in scripts/paper_protocol_cv.py). The features are then shown
as a map: PCA to 3 colours, and k-means into 4 groups. Unsupervised: no labels and no trained head are used, so the
colours show which ground LOOKS alike to DINOv3, not how rough it is. Patches with > 5 % no-data pixels are skipped.
Output: dino_patches/ (figure.png, pca.png, groups.png, features.npy, meta.json)
Run: env -u PYTHONPATH .venv-terrain/bin/python results/20261005_week08_presentation/topview/features_patches.py"""
import json, sys
from pathlib import Path
import numpy as np, torch
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from PIL import Image
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R)); sys.path.insert(0, str(R / 'scripts/dinov3_demo'))
from ml.dinov3 import features as fx
from extract_features import kmeans
T = Path(__file__).parent; O = T / 'dino_patches'; O.mkdir(exist_ok=True)
hi = np.asarray(Image.open(T / 'heldout_track_topview_64px_per_1p5m.png').convert('RGB'))
P, S = 64, 32                                   # patch 1.5 m, stride 0.75 m
rows, cols = (hi.shape[0] - P) // S + 1, (hi.shape[1] - P) // S + 1
net = fx.load_backbone().to('cuda')
feats, keep = np.zeros((rows * cols, 384), np.float32), np.zeros(rows * cols, bool)
batch, idx = [], []
def flush():
    if batch:
        f = fx.pooled_features(net, torch.stack(batch).to('cuda')).float().cpu().numpy()
        feats[idx] = f; batch.clear(); idx.clear()
for r in range(rows):
    for c in range(cols):
        tile = hi[r * S:r * S + P, c * S:c * S + P]
        if (tile.sum(axis=2) == 0).mean() > 0.05:
            continue
        keep[r * cols + c] = True
        batch.append(fx.preprocess(np.asarray(Image.fromarray(tile).resize((224, 224), Image.BILINEAR)), 224)); idx.append(r * cols + c)
        if len(batch) == 256: flush()
flush()
np.save(O / 'features.npy', feats[keep])
X = feats[keep]; X = (X - X.mean(0)) / (X.std(0) + 1e-6)
_, _, vh = np.linalg.svd(X - X.mean(0), full_matrices=False); pc = X @ vh[:3].T
lo, hi_ = np.percentile(pc, 2, 0), np.percentile(pc, 98, 0); pc = np.clip((pc - lo) / (hi_ - lo), 0, 1)
pca = np.zeros((rows * cols, 3)); pca[keep] = pc; pca[~keep] = 1
lab, _ = kmeans(X, 4)
cm = np.array([[0.89, 0.10, 0.11], [0.99, 0.75, 0.0], [0.12, 0.47, 0.71], [0.2, 0.63, 0.17]])
grp = np.ones((rows * cols, 3)); grp[keep] = cm[lab]
E0, E1, N0, N1 = -8.0, 21.0, 7.0, 52.0
ext = [E0 + 0.75, E0 + 0.75 + cols * 0.75, N1 - 0.75 - rows * 0.75, N1 - 0.75]     # cell centres of the patches
top = np.asarray(Image.open(T / 'heldout_track_topview.png'))
fig, ax = plt.subplots(1, 3, figsize=(13, 7.4))
ax[0].imshow(top, extent=[E0, E1, N0, N1]); ax[0].set_title('Drone top view (20 m)', fontsize=12)
ax[1].imshow(pca.reshape(rows, cols, 3), extent=ext, interpolation='nearest'); ax[1].set_title('DINOv3 features of each\n1.5 m patch (PCA colours)', fontsize=12)
ax[2].imshow(top, extent=[E0, E1, N0, N1]); ax[2].imshow(grp.reshape(rows, cols, 3), extent=ext, alpha=0.45, interpolation='nearest')
ax[2].set_title('DINOv3 groups (4 clusters)\nover the top view', fontsize=12)
for a in ax:
    a.set_xlim(E0, E1); a.set_ylim(N0, N1); a.set_xlabel('East (m)')
ax[0].set_ylabel('North (m)')
fig.suptitle('Held-out track: top view and the DINOv3 features extracted from it (no labels used)', fontsize=13)
fig.savefig(O / 'figure.png', dpi=150, bbox_inches='tight', facecolor='white')
Image.fromarray(np.uint8(pca.reshape(rows, cols, 3) * 255)).save(O / 'pca.png')
Image.fromarray(np.uint8(grp.reshape(rows, cols, 3) * 255)).save(O / 'groups.png')
json.dump({'model': fx.DEFAULT_MODEL, 'patch_m': 1.5, 'stride_m': 0.75, 'patch_px': P, 'dino_px': 224, 'grid': [cols, rows],
           'patches_used': int(keep.sum()), 'patches_skipped_nodata': int((~keep).sum()), 'pooling': 'mean of patch tokens',
           'clusters': 4, 'cluster_sizes': np.bincount(lab).tolist()}, open(O / 'meta.json', 'w'), indent=1)
print('grid', cols, 'x', rows, 'used', int(keep.sum()), 'clusters', np.bincount(lab).tolist())
