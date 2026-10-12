#!/usr/bin/env python3
"""Offline: H3 check for the positive-control test track -- are the strips visibly distinct at capture height?

For each nadir photo (PNG + JSON written by scripts/tt_probe.py photo: drone pose in the Husky frame, yaw, centre
depth), cut square tiles (default 2 m) on a 1 m grid whose whole footprint lies inside one layout.json strip with a
0.25 m margin, and compute per tile: mean R, G, B; gray std; Laplacian variance (gray, 3x3 kernel). Tiles are
resampled to a fixed metric resolution (default 20 mm/px) first, so photos from slightly different heights compare.
Flat-ground projection (plane at the photo's centre depth), HFOV 60 deg, north-up when yaw ~ 0.

Separability per pair of strips and feature: |mean_a - mean_b| / pooled within-strip std (Cohen's d), and a
leave-one-photo-out nearest-centroid classifier on standardized features (accuracy vs the majority-class rate).

Interpreter: herculesvenv (numpy + PIL only). Usage:
    tt_strip_stats.py OUT.json --layout results/20260926_test_track/layout.json PHOTO.png [PHOTO.png ...]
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
from PIL import Image


def inside(n, e, poly):
    ins = False
    for a in range(len(poly)):
        (n1, e1), (n2, e2) = poly[a], poly[(a + 1) % len(poly)]
        if (e1 > e) != (e2 > e) and n < n1 + (e - e1) * (n2 - n1) / (e2 - e1):
            ins = not ins
    return ins


def laplacian_var(g):
    lap = (-4 * g[1:-1, 1:-1] + g[:-2, 1:-1] + g[2:, 1:-1] + g[1:-1, :-2] + g[1:-1, 2:])
    return float(lap.var())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out", type=Path); ap.add_argument("photos", nargs="+", type=Path)
    ap.add_argument("--layout", type=Path, required=True)
    ap.add_argument("--tile-m", type=float, default=2.0); ap.add_argument("--res-m", type=float, default=0.02)
    ap.add_argument("--margin-m", type=float, default=0.25); ap.add_argument("--hfov", type=float, default=60.0)
    ap.add_argument("--e-range", type=float, nargs=2, default=None, help="only tiles with centre E in this range")
    add_overwrite_argument(ap)
    a = ap.parse_args()
    guard_outputs([a.out], overwrite=a.overwrite)
    lay = json.loads(a.layout.read_text())
    strips = lay["strips"]
    rows = []
    px_t = int(round(a.tile_m / a.res_m))
    for p in a.photos:
        m = json.loads(p.with_suffix(".json").read_text())
        img = np.asarray(Image.open(p).convert("RGB"), dtype=np.float64)
        h, w = img.shape[:2]
        nc, ec, zc = m["drone_husky_frame_ned"]
        alt = m["centre_depth_m"]
        mpp = 2 * alt * math.tan(math.radians(a.hfov / 2)) / w
        psi = math.radians(m["yaw_deg"])
        half = 0.5 * w * mpp * 0.95
        for s in strips:
            poly = s["polygon_ne_m"]
            ns = [q[0] for q in poly]; es = [q[1] for q in poly]
            for n in np.arange(math.floor(min(ns)), math.ceil(max(ns)) + 1, 1.0):
                for e in np.arange(math.floor(min(es)), math.ceil(max(es)) + 1, 1.0):
                    if a.e_range and not (a.e_range[0] <= e <= a.e_range[1]):
                        continue
                    r = a.tile_m / 2 + a.margin_m
                    if not all(inside(n + dn, e + de, poly) for dn in (-r, r) for de in (-r, r)):
                        continue
                    if abs(n - nc) + r > half or abs(e - ec) + r > half:
                        continue
                    # sample the tile on a metric grid
                    g = (np.arange(px_t) + 0.5) * a.res_m - a.tile_m / 2
                    de_, dn_ = np.meshgrid(g, -g)
                    N = n + dn_ - nc; E = e + de_ - ec
                    f = N * math.cos(psi) + E * math.sin(psi); rt = -N * math.sin(psi) + E * math.cos(psi)
                    u = w / 2 + rt / mpp; v = h / 2 - f / mpp
                    ui = np.clip(u.astype(int), 0, w - 1); vi = np.clip(v.astype(int), 0, h - 1)
                    t = img[vi, ui]
                    gray = t.mean(axis=2)
                    rows.append({"photo": p.name, "strip": s["name"], "surface": s["surface"], "n": float(n),
                                 "e": float(e), "R": float(t[..., 0].mean()), "G": float(t[..., 1].mean()),
                                 "B": float(t[..., 2].mean()), "gray_std": float(gray.std()),
                                 "lap_var": laplacian_var(gray)})
    feats = ["R", "G", "B", "gray_std", "lap_var"]
    summary = {}
    for s in strips:
        sub = [r for r in rows if r["strip"] == s["name"]]
        summary[s["name"]] = {"surface": s["surface"], "tiles": len(sub),
                              **{f: [float(np.mean([r[f] for r in sub])) if sub else None,
                                     float(np.std([r[f] for r in sub])) if sub else None] for f in feats}}
    pairs = {}
    names = [s["name"] for s in strips]
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            A = [r for r in rows if r["strip"] == names[i]]; B = [r for r in rows if r["strip"] == names[j]]
            if len(A) < 2 or len(B) < 2:
                continue
            d = {}
            for f in feats:
                xa = np.array([r[f] for r in A]); xb = np.array([r[f] for r in B])
                sp = math.sqrt((xa.var(ddof=1) * (len(xa) - 1) + xb.var(ddof=1) * (len(xb) - 1)) / (len(xa) + len(xb) - 2))
                d[f] = float(abs(xa.mean() - xb.mean()) / sp) if sp > 0 else float("inf")
            pairs[f"{names[i]}-{names[j]}"] = d
    # leave-one-photo-out nearest centroid on standardized features
    X = np.array([[r[f] for f in feats] for r in rows]); y = np.array([r["strip"] for r in rows])
    ph = np.array([r["photo"] for r in rows])
    correct = 0; total = 0
    if len(set(ph)) > 1:
        for q in sorted(set(ph)):
            tr, te = ph != q, ph == q
            if len(set(y[tr])) < 2:
                continue
            mu, sd = X[tr].mean(0), X[tr].std(0) + 1e-9
            cents = {c: ((X[tr][y[tr] == c] - mu) / sd).mean(0) for c in set(y[tr])}
            for x, yy in zip((X[te] - mu) / sd, y[te]):
                pred = min(cents, key=lambda c: np.sum((x - cents[c]) ** 2))
                correct += pred == yy; total += 1
    maj = max([np.mean(y == c) for c in set(y)]) if len(y) else None
    res = {"layout": str(a.layout), "photos": [str(p) for p in a.photos], "tile_m": a.tile_m, "res_m": a.res_m,
           "features": feats, "per_strip": summary, "cohens_d": pairs,
           "lopo_nearest_centroid_acc": (correct / total) if total else None, "lopo_tiles": total,
           "majority_rate": maj, "tiles": rows}
    a.out.write_text(json.dumps(res, indent=1))
    for k, v in summary.items():
        print(k, v["surface"], "tiles", v["tiles"], " ".join(f"{f} {v[f][0]:.1f}+-{v[f][1]:.1f}" for f in feats if v[f][0] is not None))
    for k, v in pairs.items():
        print("d", k, " ".join(f"{f} {x:.2f}" for f, x in v.items()))
    print("LOPO nearest-centroid acc", res["lopo_nearest_centroid_acc"], "on", total, "tiles; majority", maj)


if __name__ == "__main__":
    main()
