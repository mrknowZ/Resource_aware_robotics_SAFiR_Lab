#!/usr/bin/env python3
"""COLMAP structure-from-motion on a REAL drone video (PROTOCOL.md Addendum E, part A). Run with .venv-photo/bin/python.

1. frames: every --every-th video frame with the gimbal looking down (pitch ≤ −60°) inside [t0, t1] of the drone clock
   (or all), resized to --width, written as JPEG to OUT/images (file name = video frame number).
2. COLMAP (pycolmap, CPU): SIFT features (single shared camera, SIMPLE_RADIAL, focal prior from the Mini 5 Pro: 2590 px at
   3840), sequential matching (--overlap) + loop detection off, incremental mapping. The largest model is kept.
Output: OUT/images, OUT/database.db, OUT/sparse/<k>/, OUT/sfm_summary.json.
Usage: drone_sfm.py --video V --telemetry CSV --out DIR [--every 12] [--width 1920] [--frames F0 F1] [--gpu]
"""

if __package__:
    from .output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
else:
    try:
        from output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
    except ModuleNotFoundError:  # importlib file-based loading from repository tests
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
import argparse
import json
import time
from pathlib import Path

import cv2
import numpy as np
import pycolmap


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--video', required=True); ap.add_argument('--telemetry', required=True); ap.add_argument('--out', required=True, type=Path)
    ap.add_argument('--every', type=int, default=12); ap.add_argument('--width', type=int, default=1920)
    ap.add_argument('--frames', type=int, nargs=2, default=None); ap.add_argument('--overlap', type=int, default=12)
    ap.add_argument('--mapping-only', action='store_true', help='reuse OUT/database.db (features + matches) and only run mapping')
    ap.add_argument('--global-sfm', action='store_true', help='GLOMAP global mapping instead of incremental (much faster)')
    ap.add_argument('--gpu', action='store_true', help='CUDA SIFT, matching and bundle adjustment (needs .venv-photo-gpu / pycolmap-cuda12)')
    add_overwrite_argument(ap); a = ap.parse_args(); guard_outputs([a.out], overwrite=a.overwrite)
    img_dir = a.out / 'images'; img_dir.mkdir(parents=True, exist_ok=True)
    tel = np.genfromtxt(a.telemetry, delimiter=',', names=True); gp = tel['gimbal_pitch_deg']
    f0, f1 = a.frames if a.frames else (0, len(gp) - 1)
    want = [f for f in range(f0, f1 + 1, a.every) if gp[f] <= -60]
    t = time.time()
    if not any(img_dir.iterdir()):
        cap = cv2.VideoCapture(a.video); cap.set(cv2.CAP_PROP_POS_FRAMES, want[0]); pos = want[0]; ws = set(want)
        while pos <= want[-1]:
            if not cap.grab():
                break
            if pos in ws:
                ok, img = cap.retrieve(); h = int(round(img.shape[0] * a.width / img.shape[1]))
                cv2.imwrite(str(img_dir / f'{pos:06d}.jpg'), cv2.resize(img, (a.width, h), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 92])
            pos += 1
    n_img = len(list(img_dir.glob('*.jpg'))); print(f'{n_img} frames ({time.time() - t:.0f} s)', flush=True)
    db = a.out / 'database.db'
    if db.exists() and not a.mapping_only:
        db.unlink()
    f = 2590.0 * a.width / 3840.0
    reader = pycolmap.ImageReaderOptions(); reader.camera_model = 'SIMPLE_RADIAL'
    w = a.width; h = int(round(2160 * a.width / 3840)); reader.camera_params = f'{f},{w / 2},{h / 2},0'
    sift = pycolmap.FeatureExtractionOptions(); sift.sift.max_num_features = 6000; sift.use_gpu = a.gpu
    dev = pycolmap.Device.cuda if a.gpu else pycolmap.Device.auto
    if not a.mapping_only:
      pycolmap.extract_features(db, img_dir, camera_mode=pycolmap.CameraMode.SINGLE, reader_options=reader, extraction_options=sift, device=dev)
    print(f'features done ({time.time() - t:.0f} s)', flush=True)
    seq = pycolmap.SequentialPairingOptions(); seq.overlap = a.overlap; seq.loop_detection = False
    mo = pycolmap.FeatureMatchingOptions(); mo.use_gpu = a.gpu
    if not a.mapping_only:
        pycolmap.match_sequential(db, pairing_options=seq, matching_options=mo, device=dev)
    print(f'matching done ({time.time() - t:.0f} s)', flush=True)
    sp = a.out / ('sparse_global' if a.global_sfm else ('sparse_gpu' if a.mapping_only else 'sparse')); sp.mkdir(exist_ok=True)
    if a.global_sfm:
        maps = pycolmap.global_mapping(db, img_dir, sp, options=pycolmap.GlobalPipelineOptions())
    else:
        opts = pycolmap.IncrementalPipelineOptions()
        if a.gpu:
            opts.ba_use_gpu = True
        maps = pycolmap.incremental_mapping(db, img_dir, sp, options=opts)
    sizes = {k: (m.num_reg_images(), m.num_points3D()) for k, m in maps.items()}
    best = max(sizes, key=lambda k: sizes[k][0]) if sizes else None
    summ = dict(sparse_dir=sp.name, frames=n_img, models={str(k): dict(images=v[0], points=v[1]) for k, v in sizes.items()}, best=str(best),
                seconds=round(time.time() - t), every=a.every, width=a.width, overlap=a.overlap, gpu=a.gpu, global_sfm=a.global_sfm)
    if best is not None:
        m = maps[best]; summ['mean_reproj_px'] = round(float(m.compute_mean_reprojection_error()), 3)
    json.dump(summ, open(a.out / 'sfm_summary.json', 'w'), indent=1); print(json.dumps(summ))


if __name__ == '__main__':
    main()
