#!/usr/bin/env python3
"""Draw the measured roughness onto the aerial frames, so a human can inspect it.

Every quantitative claim about this data so far has been made on 64x64 crops
covering 2 m of ground. A person looking at the full 1280x1280 frame sees far
more: vegetation against gravel against packed surface. This renders the two
together -- the frame as flown, with the robot's own IMU measurement drawn at
the exact ground position it was measured -- so the terrain a human can name can
be checked against the roughness the robot actually felt.

Colour: blue = smooth, red = rough, scaled by percentile because Mz is heavily
skewed (a few samples are 100x the median).
"""

if __package__:
    from .field.output_safety import guard_outputs, add_overwrite_argument
else:
    from field.output_safety import guard_outputs, add_overwrite_argument
import argparse
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw


def load_manifest(p):
    m = json.loads(Path(p).read_text())
    return {round(float(im['t']), 6): im for im in m['images']}, m['images']


def colour(v, lo, hi):
    """Blue -> cyan -> yellow -> red over the percentile range."""
    x = 0.0 if hi <= lo else float(np.clip((v - lo) / (hi - lo), 0, 1))
    if x < 0.5:
        f = x / 0.5
        return (int(30 + 0 * f), int(80 + 175 * f), int(255 - 55 * f))
    f = (x - 0.5) / 0.5
    return (int(30 + 225 * f), int(255 - 175 * f), int(200 - 200 * f))


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('dataset', help='dataset.json containing xy_yaw and Mz')
    ap.add_argument('manifest', help='run_manifest.json with world_to_pixel per frame')
    ap.add_argument('outdir')
    ap.add_argument('--run-id', default=None, help='restrict to one run_id')
    ap.add_argument('--metric', default='Mz')
    ap.add_argument('--patch-m', type=float, default=2.0,
                    help='draw the labelled patch footprint at this size')
    ap.add_argument('--max-frames', type=int, default=12)
    add_overwrite_argument(ap)
    args = ap.parse_args()
    guard_outputs([args.outdir], overwrite=args.overwrite)

    ds = Path(args.dataset).resolve()
    data = json.loads(ds.read_text())
    S = [s for s in data['samples']
         if args.run_id is None or s['run_id'] == args.run_id]
    if not S:
        raise SystemExit('no samples for that run_id')
    by_t, images = load_manifest(args.manifest)

    vals = np.array([s[args.metric] for s in S], float)
    lo, hi = float(np.percentile(vals, 5)), float(np.percentile(vals, 95))
    print(f'{len(S)} samples, {args.metric} colour range {lo:.4f} .. {hi:.4f} '
          f'(5th-95th pct; full range {vals.min():.4f} .. {vals.max():.4f})')

    out = Path(args.outdir); out.mkdir(parents=True, exist_ok=True)
    # Choose frames that actually contain samples, spread through the run.
    frames = sorted({round(float(s['image_time_mapped']), 6) for s in S})
    step = max(1, len(frames) // args.max_frames)
    chosen = frames[::step][:args.max_frames]

    written = 0
    for t_img in chosen:
        im_rec = by_t.get(t_img)
        if im_rec is None:
            continue
        path = Path(im_rec['path'])
        if not path.is_absolute():
            path = Path(args.manifest).parent / path
        if not path.exists():
            continue
        im = Image.open(path).convert('RGB')
        dr = ImageDraw.Draw(im, 'RGBA')
        H = np.array(im_rec['world_to_pixel'], float)

        def to_px(x_enu, y_enu):
            q = H @ np.array([x_enu, y_enu, 1.0])
            return (q[0] / q[2], q[1] / q[2]) if abs(q[2]) > 1e-9 else None

        drawn = 0
        for s in S:
            x, y, yaw = s['xy_yaw']
            p = to_px(x, y)
            if p is None:
                continue
            u, v = p
            if not (-200 < u < im.width + 200 and -200 < v < im.height + 200):
                continue
            c = colour(s[args.metric], lo, hi)
            # Patch footprint, rotated to the robot heading.
            h = args.patch_m / 2.0
            corners = []
            for dx, dy in ((h, h), (h, -h), (-h, -h), (-h, h)):
                fx = x + math.cos(yaw) * dx - math.sin(yaw) * dy
                fy = y + math.sin(yaw) * dx + math.cos(yaw) * dy
                q = to_px(fx, fy)
                if q is None:
                    corners = []
                    break
                corners.append(q)
            if corners:
                dr.polygon(corners, outline=c + (255,), fill=c + (70,))
            r = 7
            dr.ellipse([u - r, v - r, u + r, v + r], fill=c + (255,),
                       outline=(0, 0, 0, 255))
            drawn += 1
        if drawn == 0:
            continue
        # Legend
        dr.rectangle([8, 8, 360, 96], fill=(0, 0, 0, 170))
        dr.text((18, 18), f't = {t_img:.1f}s   {drawn} labelled patches shown',
                fill=(255, 255, 255, 255))
        for i in range(300):
            c = colour(lo + (hi - lo) * i / 299.0, lo, hi)
            dr.rectangle([18 + i, 48, 19 + i, 72], fill=c + (255,))
        dr.text((18, 76), f'smooth {lo:.3f}', fill=(255, 255, 255, 255))
        dr.text((250, 76), f'rough {hi:.3f}', fill=(255, 255, 255, 255))
        im.save(out / f'labelled_{t_img:08.2f}.png')
        written += 1
    print(f'wrote {written} annotated frames to {out}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
