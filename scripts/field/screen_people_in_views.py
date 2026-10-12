#!/usr/bin/env python3
"""Exclude drone-patch views whose ground footprint overlaps a PERSON in the full source frame. REAL data, offline.

Why full frames: on 1.5 m patches a person is often only partly visible (legs, a cap at the edge) and a COCO detector
scores those low (0.12–0.23 seen on video 0022) or misses them; in the full frame the whole body is visible.
Detector: torchvision fasterrcnn_resnet50_fpn_v2 (COCO, class person), frame resized to --det-width.
A view is excluded when EITHER
  (a) its patch quadrilateral (cut_drone_patches.py `corners_px`, work px) intersects a full-frame person box
      (score ≥ --score) enlarged by --margin (fraction of the box size on each side), OR
  (b) the detector run on the patch itself (upscaled to 512 px) scores a person ≥ --patch-score.
Neither alone was enough on video 0022: seen from above, a white-shirted operator scored only 0.13 in the full frame,
and partial people (legs, a cap) score low on the patch. Thresholds are chosen by inspecting contact sheets.

Usage: screen_people_in_views.py VIDEO VIEWS_JSON OUT_JSON [--score 0.05] [--patch-score 0.10] [--margin 0.15]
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

import cv2
import numpy as np
import torch
import torchvision


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('video'); ap.add_argument('views'); ap.add_argument('out')
    ap.add_argument('--score', type=float, default=0.05); ap.add_argument('--patch-score', type=float, default=0.10); ap.add_argument('--margin', type=float, default=0.15)
    ap.add_argument('--det-width', type=int, default=1920)
    add_overwrite_argument(ap); a = ap.parse_args(); guard_outputs([a.out], overwrite=a.overwrite)
    V = json.load(open(a.views))
    views = [(p['patch_id'], v) for p in V['patches'] for v in p['views'] if 'image' in v]
    frames = sorted({v['view_frame'] for _, v in views})
    net = torchvision.models.detection.fasterrcnn_resnet50_fpn_v2(weights='DEFAULT', box_score_thresh=0.05).eval().cuda()
    cap = cv2.VideoCapture(a.video); W0 = cap.get(3); H0 = cap.get(4)
    dh = int(round(a.det_width * H0 / W0)); want = set(frames); boxes = {}; pos = frames[0]
    cap.set(cv2.CAP_PROP_POS_FRAMES, pos)
    with torch.no_grad():
        while pos <= frames[-1]:
            if not cap.grab():
                break
            if pos in want:
                ok, img = cap.retrieve()
                im = cv2.cvtColor(cv2.resize(img, (a.det_width, dh), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB)
                o = net([torch.from_numpy(im).permute(2, 0, 1).float().div(255).cuda()])[0]
                k = (o['labels'] == 1)
                boxes[pos] = [(b.tolist(), float(s)) for b, s in zip(o['boxes'][k].cpu(), o['scores'][k].cpu())]
            pos += 1
    base = __import__('pathlib').Path(a.views).parent; pscore = {}
    with torch.no_grad():
        for i in range(0, len(views), 32):
            b = [torch.from_numpy(cv2.cvtColor(cv2.resize(cv2.imread(str(base / v['image'])), (512, 512),
                 interpolation=cv2.INTER_CUBIC), cv2.COLOR_BGR2RGB)).permute(2, 0, 1).float().div(255).cuda()
                 for _, v in views[i:i + 32]]
            for (_, v), o in zip(views[i:i + 32], net(b)):
                q = o['scores'][o['labels'] == 1]; pscore[v['image']] = float(q.max()) if len(q) else 0.0
    excluded, kept = [], 0
    for pid, v in views:
        s = a.det_width / v['work_width']                      # work px → detection px
        quad = (np.array(v['corners_px']) * s).astype(np.float32)
        hit = 0.0
        for (x0, y0, x1, y1), sc in boxes.get(v['view_frame'], []):
            if sc < a.score:
                continue
            mx, my = (x1 - x0) * a.margin, (y1 - y0) * a.margin
            rect = np.array([[x0 - mx, y0 - my], [x1 + mx, y0 - my], [x1 + mx, y1 + my], [x0 - mx, y1 + my]], np.float32)
            inter, _ = cv2.intersectConvexConvex(quad, rect)
            if inter > 0:
                hit = max(hit, sc)
        ps = pscore[v['image']]
        if hit or ps >= a.patch_score:
            excluded.append(dict(image=v['image'], patch_id=pid, frame=v['view_frame'], person_frame=hit, person_patch=ps))
        else:
            kept += 1
    json.dump(dict(note=__doc__.split('\n\n')[0], video=a.video, views=a.views, score=a.score, patch_score=a.patch_score, margin=a.margin,
                   det_width=a.det_width, model='fasterrcnn_resnet50_fpn_v2 COCO sha256 dd69338a24b8d7381807e247652bdc356325bcbaf1cd3e092e00e0a1a58706bf',
                   n_views=len(views), n_frames=len(frames), excluded=excluded,
                   frame_person_boxes={str(f): b for f, b in boxes.items() if b}), open(a.out, 'w'), indent=0)
    print(f'{len(views)} views, {len(frames)} frames, excluded {len(excluded)}, kept {kept}')


if __name__ == '__main__':
    main()
