#!/usr/bin/env python3
"""DINOv2 / DINOv3 features of every saved frame (drone 1 per s; front camera 1 per s). REAL data, GPU.

For each model and camera: frozen backbone on the whole frame (drone 1920 px frame -> 896 x 504/512; front 640 x 480 ->
672 x 504/512, multiples of the 14 / 16 px stride); a PCA fitted on tokens of up to 300 frames of that camera gives
  * features/<frame>.npz : the 32 strongest PCA components per token (float16, grid rows x cols x 32), and the grid size
  * view/<frame>.jpg     : the frame next to the first 3 PCA components as colours (similar look = similar colour)
  * pca_basis.npz        : mean, components (32 x C), explained variance — to rebuild the 384-d features approximately
Full 384-d tokens are not stored (≈ 10 MB per frame; disk is 99 % full).
Writes datasets/20261012_SAFIR_dataset/dino/<model>/<camera>/<rec or video>/...
"""
import csv
import sys
from pathlib import Path

import cv2
import numpy as np
import torch
import torch.nn.functional as Fnn

ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT))
DS = ROOT / 'datasets/20261012_SAFIR_dataset'; DEV = 'cuda'
MEAN = torch.tensor([0.485, 0.456, 0.406], device=DEV).view(1, 3, 1, 1); STD = torch.tensor([0.229, 0.224, 0.225], device=DEV).view(1, 3, 1, 1)


def backbone(name):
    if name == 'dinov2':
        from ml.dinov2 import features as fx
        net = fx.load_backbone(fx.DEFAULT_REPO_PATH, fx.DEFAULT_WEIGHTS_PATH).to(DEV).eval(); return (lambda x: fx.patch_tokens(net, x)), 14
    from ml.dinov3 import features as fx
    net = fx.load_backbone(fx.DEFAULT_MODEL).to(DEV).eval(); return (lambda x: fx.patch_tokens(net, x)), 16


def frame_lists():
    out = {}
    for d in sorted((DS / 'drone').iterdir()):
        rows = list(csv.DictReader(open(d / 'frames.csv'))); out[('drone', d.name)] = [(d / r['image'], r['frame']) for r in rows]
    for d in sorted((DS / 'front').iterdir()):
        rows = list(csv.DictReader(open(d / 'frames.csv'))); t = np.array([float(r['t_robot']) for r in rows])
        keep, last = [], -1e9
        for r, tt in zip(rows, t):                                                   # 1 frame per second
            if tt - last >= 1.0:
                keep.append((d / r['image'], r['frame'])); last = tt
        out[('front', d.name)] = keep
    return out


def main():
    lists = frame_lists()
    for model in ('dinov2', 'dinov3'):
        fwd, ps = backbone(model)
        for cam in ('drone', 'front'):
            W, H = (896, 504 if ps == 14 else 512) if cam == 'drone' else (672, 504 if ps == 14 else 512)
            items = [(k, p, f) for k, v in lists.items() if k[0] == cam for p, f in v]
            def tokens(paths):
                ims = [cv2.resize(cv2.imread(str(p))[..., ::-1], (W, H), interpolation=cv2.INTER_AREA) for p in paths]
                x = torch.from_numpy(np.stack(ims)).to(DEV).permute(0, 3, 1, 2).float().div(255)
                return fwd((x - MEAN) / STD).float(), ims
            # PCA basis from up to 300 frames of this camera
            sel = [items[i] for i in np.linspace(0, len(items) - 1, min(300, len(items))).astype(int)]
            T = torch.cat([tokens([p])[0][0][torch.randperm(H // ps * W // ps, device=DEV)[:200]] for _, p, _ in sel])
            mu = T.mean(0); U, S_, Vh = torch.linalg.svd(T - mu, full_matrices=False); comp = Vh[:32]; ev = (S_ ** 2 / (S_ ** 2).sum())[:32]
            base = DS / 'dino' / model / cam; base.mkdir(parents=True, exist_ok=True)
            np.savez(base / 'pca_basis.npz', mean=mu.cpu().numpy(), components=comp.cpu().numpy(), explained_variance_ratio=ev.cpu().numpy(), stride_px=ps, input_wh=[W, H])
            P3 = None
            for i in range(0, len(items), 16):
                chunk = items[i:i + 16]; Tb, ims = tokens([p for _, p, _ in chunk]); Z = ((Tb - mu) @ comp.T).cpu().numpy()          # (B, N, 32)
                if P3 is None:
                    lo, hi = np.percentile(Z[..., :3], 1, axis=(0, 1)), np.percentile(Z[..., :3], 99, axis=(0, 1)); P3 = (lo, hi)
                for (key, p, fr), z, im in zip(chunk, Z, ims):
                    d = base / key[1]; (d / 'features').mkdir(parents=True, exist_ok=True); (d / 'view').mkdir(parents=True, exist_ok=True)
                    g = z.reshape(H // ps, W // ps, 32)
                    np.savez_compressed(d / 'features' / f'{int(fr):06d}.npz', pca32=g.astype(np.float16), grid=np.array(g.shape[:2]))
                    rgb = np.clip((g[..., :3] - P3[0]) / (P3[1] - P3[0]), 0, 1); rgb = cv2.resize((rgb * 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_NEAREST)
                    cv2.imwrite(str(d / 'view' / f'{int(fr):06d}.jpg'), np.hstack([im, rgb])[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 80])
            print(f'{model} {cam}: {len(items)} frames, PCA-32 keeps {float(ev.sum()):.0%} of the variance', flush=True)
        del fwd; torch.cuda.empty_cache()


if __name__ == '__main__':
    main()
