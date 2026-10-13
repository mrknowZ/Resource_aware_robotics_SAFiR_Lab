#!/usr/bin/env python3
"""Run the deployed real-data ResNet18 models (models/20261010_s3_v3_final: Mz, Momega, motor energy) on straight-down
frames of a drone video the models never saw, and draw the predictions on the frames. REAL images, NO LABELS: there is
no robot log for these frames, so nothing here is a test error; it only shows what the model predicts.

Scale: --m-per-px (from an object of known size, e.g. the robot). Patches: 1.5 m squares on a --stride grid, cut at the
training detail (1.5 m -> --detail-px px, about the 15 mm/px of the session-3 training patches, then 128 px), predicted at
4 rotations and averaged. Patches touching a --exclude box (robot, people) are skipped, or with --fill each box is
first filled with the same-size block of ground next to it (above, below, left or right, the first that is inside the
image and clear of every box), so the surface under the robot can still be predicted.
Usage: predict_unseen_drone_frames.py --frames DIR --m-per-px 0.00156 --exclude JSON --out DIR
"""
import argparse
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / 'scripts')); sys.path.insert(0, str(ROOT))
from build_costmap import Predictor  # noqa: E402

MODELS = (('Mz', 'vibration Mz'), ('Momega', 'bumpiness Mω'), ('E_motor_J', 'motor energy J / 1.5 m'))


def fill_boxes(img, boxes):
    img = img.copy(); H, W = img.shape[:2]
    clear = lambda x0, y0, x1, y1: x0 >= 0 and y0 >= 0 and x1 <= W and y1 <= H and not any(
        x0 < b[2] and x1 > b[0] and y0 < b[3] and y1 > b[1] for b in boxes)
    for b in boxes:
        x0, y0, x1, y1 = [int(v) for v in b]; w, h = x1 - x0, y1 - y0
        for dx, dy in ((0, -h), (0, h), (-w, 0), (w, 0), (0, -2 * h), (0, 2 * h)):
            if clear(x0 + dx, y0 + dy, x1 + dx, y1 + dy):
                img[y0:y1, x0:x1] = img[y0 + dy:y1 + dy, x0 + dx:x1 + dx]; break
        else:
            raise SystemExit(f'no clear neighbouring block for box {b}')
    return img


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--frames', required=True); ap.add_argument('--m-per-px', type=float, required=True)
    ap.add_argument('--exclude', default=None, help='JSON {frame_stem: [[x0, y0, x1, y1], ...]} in full-frame pixels')
    ap.add_argument('--stride', type=float, default=0.75); ap.add_argument('--patch-m', type=float, default=1.5)
    ap.add_argument('--detail-px', type=int, default=100); ap.add_argument('--out', required=True)
    ap.add_argument('--fill', action='store_true', help='fill exclude boxes with neighbouring ground instead of skipping')
    ap.add_argument('--models', default=str(ROOT / 'models/20261010_s3_v3_final')); ap.add_argument('--device', default='cuda')
    a = ap.parse_args(); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    excl = json.load(open(a.exclude)) if a.exclude else {}
    P = {k: Predictor('resnet18', Path(a.models) / f'resnet18_{k}' / 'model.pt', a.device) for k, _ in MODELS}
    n = int(round(a.patch_m / a.m_per_px)); st = int(round(a.stride / a.m_per_px)); rows = []
    for f in sorted(Path(a.frames).glob('*.jpg')):
        img = cv2.imread(str(f)); H, W = img.shape[:2]; boxes = excl.get(f.stem, [])
        if a.fill:
            img = fill_boxes(img, boxes); cv2.imwrite(str(out / f'{f.stem}_filled.jpg'), img); boxes = []
        for y in range(0, H - n + 1, st):
            for x in range(0, W - n + 1, st):
                if any(x < b[2] and x + n > b[0] and y < b[3] and y + n > b[1] for b in boxes):
                    continue
                p = cv2.resize(cv2.resize(img[y:y + n, x:x + n], (a.detail_px, a.detail_px), interpolation=cv2.INTER_AREA), (128, 128),
                               interpolation=cv2.INTER_LINEAR)
                views = [Image.fromarray(cv2.cvtColor(np.rot90(p, k).copy(), cv2.COLOR_BGR2RGB)) for k in range(4)]
                r = dict(frame=f.stem, x=x, y=y, size_px=n)
                for k, _ in MODELS:
                    r[k] = float(np.mean(P[k](views)))
                rows.append(r)
        print(f.stem, sum(r['frame'] == f.stem for r in rows), 'patches', flush=True)
    json.dump(dict(filled=a.fill, m_per_px=a.m_per_px, patch_m=a.patch_m, stride_m=a.stride, detail_px=a.detail_px, models=a.models,
                   note='REAL frames, NO labels: predictions only', patches=rows), open(out / 'predictions.json', 'w'), indent=1)
    # ---------- figures: one per frame, 3 metric overlays; colour range fixed per metric over all frames
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    rng = {k: np.percentile([r[k] for r in rows], [2, 98]) for k, _ in MODELS}
    for f in sorted(Path(a.frames).glob('*.jpg')):
        R = [r for r in rows if r['frame'] == f.stem]; img = cv2.imread(str(f))[..., ::-1]; H, W = img.shape[:2]
        if a.fill:
            img = cv2.imread(str(out / f'{f.stem}_filled.jpg'))[..., ::-1]
        fig, ax = plt.subplots(1, 4, figsize=(24, 3.9), constrained_layout=True)
        ax[0].imshow(img); ax[0].set_title(f'{f.stem}: ' + ('red = robot/person, filled with ground next to it' if a.fill else 'red boxes skipped'), fontsize=11)
        for b in excl.get(f.stem, []):
            for a_ in ax:
                a_.add_patch(plt.Rectangle((b[0], b[1]), b[2] - b[0], b[3] - b[1], fill=False, ec='red', lw=2))
        for a_, (k, lab) in zip(ax[1:], MODELS):
            S = np.zeros((H, W)); C = np.zeros((H, W))
            for r in R:
                S[r['y']:r['y'] + n, r['x']:r['x'] + n] += r[k]; C[r['y']:r['y'] + n, r['x']:r['x'] + n] += 1
            m = np.where(C > 0, S / np.maximum(C, 1), np.nan)
            a_.imshow(img); im = a_.imshow(m, cmap='magma', vmin=rng[k][0], vmax=rng[k][1], alpha=0.55)
            a_.set_title(f'predicted {lab}', fontsize=11); fig.colorbar(im, ax=a_, fraction=0.03)
        for a_ in ax:
            a_.axis('off')
        fig.savefig(out / f'{f.stem}_pred.jpg', dpi=55); plt.close(fig)


if __name__ == '__main__':
    main()
