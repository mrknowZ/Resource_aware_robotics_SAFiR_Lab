#!/usr/bin/env python3
"""Split a capture into EVERY clean-IMU segment, instead of keeping only the longest.

scripts/trim_to_clean_segment.py keeps the single longest run of regularly-sampled
IMU and discards the rest. That is wasteful and it is not even the best window:
on 20260921_140527 the longest segment was the operator's fast section and
yielded 1 sample, while the discarded shorter segment yielded 14. On
20260921_141909 ten dropped ticks chop 180 s of good driving into five pieces,
of which the longest is 63 s.

This writes one staged view per clean segment, with the drone frames symlinked so
the source capture is never modified. Each segment gets its own run_id, but they
all share ONE site_id by default: they come from a single physical drive, so
treating them as independent sites would make a site-holdout evaluation
optimistic. Nothing here resamples, interpolates or fills a missing sample.
"""

if __package__:
    from .field.output_safety import guard_outputs, add_overwrite_argument
else:
    try:
        from field.output_safety import guard_outputs, add_overwrite_argument
    except ModuleNotFoundError:  # file-based test imports from the repository root
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument
import argparse
import json
import math
from pathlib import Path

import numpy as np

POSE = 'pose_world_frame.txt'


def clean_segments(imu_t, tol, min_s):
    dt = np.diff(imu_t)
    med = float(np.median(dt))
    ok = np.abs(dt / med - 1.0) <= tol
    segs, start = [], 0
    for i, good in enumerate(ok):
        if not good:
            if (imu_t[i] - imu_t[start]) >= min_s:
                segs.append((float(imu_t[start]), float(imu_t[i])))
            start = i + 1
    if (imu_t[-1] - imu_t[start]) >= min_s:
        segs.append((float(imu_t[start]), float(imu_t[-1])))
    return segs, med


def motion_quality(pose, lo, hi, smin, smax, yrmax, gapmax):
    """Fraction of pose intervals inside the label window's criteria."""
    p = pose[(pose[:, 0] >= lo) & (pose[:, 0] <= hi)]
    if len(p) < 3:
        return 0.0, 0.0
    dt = np.diff(p[:, 0])
    sp = np.linalg.norm(np.diff(p[:, 1:3], axis=0), axis=1) / np.maximum(dt, 1e-9)
    q = p[:, 4:8]
    yaw = np.arctan2(2 * (q[:, 0] * q[:, 3] + q[:, 1] * q[:, 2]),
                     1 - 2 * (q[:, 2] ** 2 + q[:, 3] ** 2))
    yr = np.abs(np.diff(np.unwrap(yaw)) / np.maximum(dt, 1e-9))
    good = (dt <= gapmax) & (sp >= smin) & (sp <= smax) & (yr <= yrmax)
    return float(good.mean()), float(np.median(sp))


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('capture_dir')
    ap.add_argument('out_root', help='directory to write staged segment views into')
    ap.add_argument('--husky', default='Husky1')
    ap.add_argument('--drone', default='Drone1')
    ap.add_argument('--image-subdir', default='rgb')
    ap.add_argument('--jitter-tol', type=float, default=0.02)
    ap.add_argument('--min-segment-s', type=float, default=8.0)
    ap.add_argument('--min-valid-fraction', type=float, default=0.5,
                    help='skip segments whose motion is mostly outside the label '
                         'window criteria; they cost import time and yield nothing')
    ap.add_argument('--min-speed', type=float, default=0.3)
    ap.add_argument('--max-speed', type=float, default=1.5)
    ap.add_argument('--max-yaw-rate', type=float, default=0.2)
    ap.add_argument('--max-pose-gap-s', type=float, default=0.3)
    add_overwrite_argument(ap)
    args = ap.parse_args()
    guard_outputs([args.out_root], overwrite=args.overwrite)

    cap = Path(args.capture_dir).resolve()
    out_root = Path(args.out_root).resolve()
    imu = np.loadtxt(cap / args.husky / 'imu.txt')
    hp = np.loadtxt(cap / args.husky / POSE)
    dp = np.loadtxt(cap / args.drone / POSE)
    meta_path = cap / 'metadata.json'
    meta = json.loads(meta_path.read_text()) if meta_path.is_file() else {}
    if 'ground_ned_z' not in meta:
        # Reconstruct from the first logged Husky pose: the importer needs it, and
        # the capture script records exactly this value at start of run.
        meta['ground_ned_z'] = float(hp[0, 3])
        meta['ground_ned_z_source'] = 'reconstructed from first Husky pose row'
        print(f"metadata.json lacked ground_ned_z; reconstructed as "
              f"{meta['ground_ned_z']:.4f} from the first pose row")

    segs, med = clean_segments(imu[:, 0], args.jitter_tol, args.min_segment_s)
    print(f'IMU median dt {med:.6f}s ({1/med:.1f} Hz); '
          f'{len(segs)} clean segments >= {args.min_segment_s:.0f}s')
    out_root.mkdir(parents=True, exist_ok=True)
    kept = []
    for i, (lo, hi) in enumerate(segs):
        frac, medsp = motion_quality(hp, lo, hi, args.min_speed, args.max_speed,
                                     args.max_yaw_rate, args.max_pose_gap_s)
        tag = f'seg{i:02d}'
        verdict = 'keep' if frac >= args.min_valid_fraction else 'SKIP (little usable motion)'
        print(f'  {tag}: t={lo:7.1f}-{hi:7.1f}s ({hi-lo:6.1f}s)  '
              f'median speed {medsp:4.2f} m/s  valid {100*frac:3.0f}%  {verdict}')
        if frac < args.min_valid_fraction:
            continue
        d = out_root / tag
        (d / args.husky).mkdir(parents=True, exist_ok=True)
        (d / args.drone / args.image_subdir).mkdir(parents=True, exist_ok=True)
        for rel, arr in ((f'{args.husky}/imu.txt', imu),
                         (f'{args.husky}/{POSE}', hp),
                         (f'{args.drone}/{POSE}', dp)):
            sel = arr[(arr[:, 0] >= lo) & (arr[:, 0] <= hi)]
            np.savetxt(d / rel, sel, fmt='%.6f')
        n = 0
        for f in sorted((cap / args.drone / args.image_subdir).glob('*.png')):
            try:
                t = float(f.stem)
            except ValueError:
                continue
            if lo <= t <= hi:
                link = d / args.drone / args.image_subdir / f.name
                if not link.exists():
                    link.symlink_to(f.resolve())
                n += 1
        (d / 'metadata.json').write_text(json.dumps(
            {**meta, 'segment': tag, 'segment_window_s': [lo, hi],
             'source_capture': str(cap),
             'note': 'Staged view of one clean-IMU segment. Frames are symlinks; '
                     'the source capture is unmodified.'}, indent=2) + '\n')
        kept.append({'tag': tag, 'dir': str(d), 'window_s': [lo, hi],
                     'frames': n, 'valid_fraction': frac, 'median_speed': medsp})
    (out_root / 'segments.json').write_text(json.dumps(
        {'source_capture': str(cap), 'imu_median_dt_s': med,
         'segments_kept': kept}, indent=2) + '\n')
    print(f'\nkept {len(kept)} segment(s); total usable span '
          f'{sum(s["window_s"][1]-s["window_s"][0] for s in kept):.0f}s')
    print(f'wrote {out_root}/segments.json')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
