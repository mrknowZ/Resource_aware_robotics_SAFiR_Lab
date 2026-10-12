#!/usr/bin/env python3
"""Offline: build a north-up orthomosaic (NE metres) from nadir photos written by
``scripts/tt_probe.py photo`` (PNG + JSON with drone pose, yaw, centre depth) and draw a coordinate
grid, optional polygons (a layout.json) and route lines, to read positions off the map.

Flat-ground approximation: every photo is projected onto one ground plane (median of
drone_z + 0.1 + centre depth over the photos whose centre depth is within 25 % of the median
height), so trees are displaced radially; use it for layout, not for measuring tall objects.

Interpreter: .venv-terrain/bin/python (needs PIL + cv2; herculesvenv has no cv2).
Usage:
    tt_mosaic.py OUT.png PHOTO.png [PHOTO.png ...] --n0 5 --n1 62 --e0 -27 --e1 31 [--res 0.04]
                 [--layout results/20260926_test_track/layout.json] [--routes routes.json]
"""

if __package__:
    from .field.output_safety import guard_outputs, add_overwrite_argument
else:
    from field.output_safety import guard_outputs, add_overwrite_argument
import argparse
import json
import math
from pathlib import Path

import cv2
import numpy as np


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out", type=Path)
    ap.add_argument("photos", nargs="+", type=Path)
    ap.add_argument("--n0", type=float, required=True); ap.add_argument("--n1", type=float, required=True)
    ap.add_argument("--e0", type=float, required=True); ap.add_argument("--e1", type=float, required=True)
    ap.add_argument("--res", type=float, default=0.04, help="metres per output pixel")
    ap.add_argument("--grid", type=float, default=5.0)
    ap.add_argument("--layout", type=Path, default=None)
    ap.add_argument("--routes", type=Path, default=None, help="JSON list of {name, start_ne, end_ne}")
    ap.add_argument("--hfov", type=float, default=60.0)
    add_overwrite_argument(ap)
    a = ap.parse_args()
    guard_outputs([a.out], overwrite=a.overwrite)

    metas = [json.loads(p.with_suffix(".json").read_text()) for p in a.photos]
    gz = [m["drone_husky_frame_ned"][2] + 0.1 + m["centre_depth_m"] for m in metas if m.get("centre_depth_m")]
    hs = [m["centre_depth_m"] for m in metas if m.get("centre_depth_m")]
    hmed = float(np.median(hs))
    ground_z = float(np.median([g for g, h in zip(gz, hs) if abs(h - hmed) < 0.25 * hmed]))
    W = int(round((a.e1 - a.e0) / a.res)); H = int(round((a.n1 - a.n0) / a.res))
    out = np.zeros((H, W, 3), np.uint8)
    best = np.full((H, W), np.inf)
    ee, nn = np.meshgrid(a.e0 + (np.arange(W) + 0.5) * a.res, a.n1 - (np.arange(H) + 0.5) * a.res)
    for p, m in zip(a.photos, metas):
        img = cv2.imread(str(p))
        h, w = img.shape[:2]
        nc, ec, zc = m["drone_husky_frame_ned"]
        alt = ground_z - (zc + 0.1)
        mpp = 2 * alt * math.tan(math.radians(a.hfov / 2)) / w
        psi = math.radians(m["yaw_deg"])
        dn, de = nn - nc, ee - ec
        f = dn * math.cos(psi) + de * math.sin(psi)          # forward (image up)
        r = -dn * math.sin(psi) + de * math.cos(psi)         # right
        u = w / 2 + r / mpp; v = h / 2 - f / mpp
        dist = np.hypot(dn, de)
        ok = (u >= 0) & (u < w - 1) & (v >= 0) & (v < h - 1) & (dist < best)
        warped = cv2.remap(img, u.astype(np.float32), v.astype(np.float32), cv2.INTER_LINEAR)
        out[ok] = warped[ok]; best[ok] = dist[ok]

    def px(n, e):
        return int(round((e - a.e0) / a.res)), int(round((a.n1 - n) / a.res))

    g = a.grid
    for e in np.arange(math.ceil(a.e0 / g) * g, a.e1 + 1e-6, g):
        x, _ = px(0, e); cv2.line(out, (x, 0), (x, H - 1), (255, 255, 255) if e % 10 == 0 else (200, 200, 200), 1)
        cv2.putText(out, f"E{e:g}", (x + 3, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    for n in np.arange(math.ceil(a.n0 / g) * g, a.n1 + 1e-6, g):
        _, y = px(n, 0); cv2.line(out, (0, y), (W - 1, y), (255, 255, 255) if n % 10 == 0 else (200, 200, 200), 1)
        cv2.putText(out, f"N{n:g}", (3, y - 3), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    colours = [(0, 255, 255), (255, 0, 255), (255, 255, 0), (0, 128, 255), (128, 255, 0)]
    if a.layout:
        lay = json.loads(a.layout.read_text())
        for i, s in enumerate(lay["strips"]):
            pts = np.array([px(n, e) for n, e in s["polygon_ne_m"]], np.int32)
            cv2.polylines(out, [pts], True, colours[i % len(colours)], 2)
            c = pts.mean(axis=0).astype(int)
            cv2.putText(out, f"{s['name']} {s['surface']}", (int(c[0]) - 40, int(c[1])),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, colours[i % len(colours)], 2)
    if a.routes:
        for r in json.loads(a.routes.read_text()):
            p0, p1 = px(*r["start_ne"]), px(*r["end_ne"])
            cv2.arrowedLine(out, p0, p1, (0, 0, 255), 2, tipLength=0.02)
            cv2.putText(out, r["name"], p0, cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(a.out), out)
    print(f"wrote {a.out}: {W}x{H} px at {a.res} m/px, ground plane z {ground_z:.2f} (Husky frame NED)")


if __name__ == "__main__":
    main()
