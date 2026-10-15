#!/usr/bin/env python3
"""C1/C2: the supervisor's INPUTS for every 2.5 m segment of the Lake readings (SIMULATION, 2026-10-15).

UAV aerial view = the PRE-DRIVE 80 m survey photo (experiments/20261014_lake_survey/{C,E,W}/top_scene.png), the image a
planner has before driving; not the frames taken during the drive. Per segment: a 4 m x 4 m patch centred on the
segment midpoint, rotated so the direction of travel points up, resized to 224 px. Metres per pixel from the survey
altitude above ground (top_meta alt_above_husky, 60 deg FOV), north up / east right (checked by lane overlays on
2026-10-14). The survey point is the one whose photo contains the whole patch, nearest to its centre.
Reference trajectory = v_ref (x-dot) and kappa_ref (curvature, 0 for straight lanes) from readings_segments.csv.
Frozen features on the GPU: DINOv2 ViT-S/14 (ml/dinov2/features.py, pinned checkpoint) mean-pooled 384-d, and
ResNet18 ImageNet (models/pretrained/resnet18_imagenet1k_v1.pth) global-average-pooled 512-d. No fine-tuning.
Outputs (this folder): inputs_segments.csv, features.npz (keys: seg_id, dinov2, resnet18), patches/ (PNG per segment).
Run: .venv-terrain/bin/python results/20261015_predictor/build_inputs.py
"""
import csv
import json
import math
import sys
from pathlib import Path

import numpy as np
import torch
from PIL import Image

OUT = Path(__file__).resolve().parent
REPO = OUT.parents[1]
sys.path.insert(0, str(REPO))
from ml.dinov2 import features as d2  # noqa: E402

SURV = REPO / "experiments/20261014_lake_survey"
LAKE = REPO / "results/20261014_sim_readings/lake"
PATCH_M, PX = 4.0, 224


def survey_points():
    pts = {}
    for p in "CEW":
        m = json.loads((SURV / p / "top_meta.json").read_text())
        alt = m["alt_above_husky"]
        mpp = 2 * alt * math.tan(math.radians(m.get("fov_deg", 60)) / 2) / m["scene_wh"][0]
        pts[p] = {"img": Image.open(SURV / p / "top_scene.png").convert("RGB"), "x0": m["drone_global"][0],
                  "y0": m["drone_global"][1], "mpp": mpp, "w": m["scene_wh"][0]}
    return pts


def cut(pts, n, e, yaw):
    best = None
    for p, s in pts.items():
        c, r = s["w"] / 2 + (e - s["y0"]) / s["mpp"], s["w"] / 2 - (n - s["x0"]) / s["mpp"]
        half = PATCH_M * math.sqrt(2) / 2 / s["mpp"] + 2
        if half <= c <= s["w"] - half and half <= r <= s["w"] - half:
            d = math.hypot(c - s["w"] / 2, r - s["w"] / 2)
            if best is None or d < best[0]:
                best = (d, p, c, r, half)
    if best is None:
        return None, None
    _, p, c, r, half = best
    s = pts[p]
    big = s["img"].crop((int(c - half), int(r - half), int(c + half), int(r + half)))
    big = big.rotate(math.degrees(yaw), resample=Image.BILINEAR)       # travel direction -> up
    k = PATCH_M / s["mpp"] / 2
    cx, cy = big.width / 2, big.height / 2
    return big.crop((int(cx - k), int(cy - k), int(cx + k), int(cy + k))).resize((PX, PX), Image.BILINEAR), p


def main():
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    print("device:", dev)
    if dev != "cuda":
        print("WARNING: falling back to CPU (no CUDA)")
    lanes = {l["lane"]: l for l in json.loads((LAKE / "lanes.json").read_text())["lanes"]}
    segs = list(csv.DictReader((LAKE / "readings_segments.csv").open()))
    pts = survey_points()
    (OUT / "patches").mkdir(exist_ok=True)
    rows, imgs = [], []
    for s in segs:
        l = lanes[s["lane"]]
        yaw = math.atan2(l["end"][1] - l["start"][1], l["end"][0] - l["start"][0])
        patch, src = cut(pts, float(s["in_n_mid"]), float(s["in_e_mid"]), yaw)
        sid = f"{s['drive']}_k{int(s['k']):02d}"
        if patch is None:
            rows.append({"seg_id": sid, "survey": "", "patch": ""}); continue
        fn = OUT / "patches" / f"{sid}.png"
        patch.save(fn)
        rows.append({"seg_id": sid, "survey": src, "patch": str(fn.relative_to(REPO))})
        imgs.append((sid, np.asarray(patch)))
    print(f"segments {len(segs)}, patches {len(imgs)}, missing {len(segs) - len(imgs)}")
    ids = [i for i, _ in imgs]
    arr = np.stack([a for _, a in imgs])
    # DINOv2
    net = d2.load_backbone().to(dev)
    x = torch.stack([d2.preprocess(a, PX) for a in arr])
    f_d2 = torch.cat([d2.pooled_features(net, x[i:i + 64].to(dev)).cpu() for i in range(0, len(x), 64)]).numpy()
    del net
    # ResNet18 (ImageNet, frozen, pooled)
    from torchvision.models import resnet18
    r = resnet18(weights=None)
    r.load_state_dict(torch.load(REPO / "models/pretrained/resnet18_imagenet1k_v1.pth", map_location="cpu", weights_only=True))
    r.fc = torch.nn.Identity(); r.eval().to(dev)
    with torch.no_grad():
        f_r18 = torch.cat([r(x[i:i + 64].to(dev)).cpu() for i in range(0, len(x), 64)]).numpy()
    assert np.isfinite(f_d2).all() and np.isfinite(f_r18).all()
    np.savez_compressed(OUT / "features.npz", seg_id=np.array(ids), dinov2=f_d2, resnet18=f_r18,
                        note="frozen pooled features of pre-drive survey patches (4 m, travel-up, 224 px)")
    with (OUT / "inputs_segments.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print(f"features: dinov2 {f_d2.shape} (std {f_d2.std():.3f}), resnet18 {f_r18.shape} (std {f_r18.std():.3f}) -> {OUT}")


if __name__ == "__main__":
    main()
