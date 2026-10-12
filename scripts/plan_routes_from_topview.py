#!/usr/bin/env python3
"""Turn one top-down drone capture into a route-planning map.

Inputs (from a nadir capture at altitude): a Scene PNG, a DepthPlanar array and
a meta JSON holding the drone's global NED position and the Husky's position.

The Husky is used as a fiducial: its known position is compared with where it
appears in the image, and the difference (drone tilt at altitude) is removed
from every pixel-to-world conversion.

Outputs, in the input directory:
  plan_map.png    surfaces coloured, obstacles in red, 10 m grid labelled in
                  NED metres (x north, y east), candidate routes drawn if given
  plan_grid.npz   world-aligned 0.25 m grid: obstacle mask, clearance (m),
                  height (m), surface class
Validating routes: pass --routes routes.json, a list of
  {"name", "start": [x, y], "end": [x, y]}.  Each is checked for Husky
clearance, drone-corridor clearance and surface mix, and the result printed.

Surface classes are colour heuristics on the photo texture, not ground truth.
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
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ml.costmap.feasibility import validate_sampled_line
from PIL import Image, ImageDraw, ImageFont

CLASS_NAMES = {0: "gravel/road", 1: "grass", 2: "dirt", 3: "dark/other"}
CLASS_RGB = {0: (205, 205, 200), 1: (80, 170, 70), 2: (175, 125, 70), 3: (70, 70, 90)}
GRID = 0.25


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dir", type=Path)
    ap.add_argument("--husky-px", type=float, nargs=2, default=None,
                    help="measured pixel (u v) of the Husky in the scene image; omit for a "
                         "survey away from the robot (no fiducial correction -- then the "
                         "capture must be taken with the drone settled, tilt < 0.3 deg)")
    ap.add_argument("--obstacle-height", type=float, default=0.4)
    ap.add_argument("--ground", choices=["plane", "local"], default="plane",
                    help="ground model under the depth map; 'local' for sloping terrain")
    ap.add_argument("--ground-window-m", type=float, default=15.0)
    ap.add_argument("--husky-clearance", type=float, default=2.0)
    ap.add_argument("--drone-agl", type=float, default=10.0)
    ap.add_argument("--drone-clearance", type=float, default=4.0)
    ap.add_argument("--routes", type=Path)
    add_overwrite_argument(ap)
    a = ap.parse_args()
    guard_outputs([a.dir / n for n in ('routes_checked.json','plan_grid.npz','plan_map.png')], overwrite=a.overwrite)

    m = json.loads((a.dir / "top_meta.json").read_text())
    rgb = np.asarray(Image.open(a.dir / "top_scene.png").convert("RGB")).astype(float)
    dep = np.load(a.dir / "top_depth.npy").astype(float)
    Hs, Ws, _ = rgb.shape
    Hd, Wd = dep.shape
    alt = m["alt_above_husky"]
    mpp_s = 2 * alt * math.tan(math.radians(30)) / Ws          # scene FOV 60
    mpp_d = 2 * alt * math.tan(math.radians(45)) / Wd          # depth FOV 90 (default)
    dx0, dy0 = m["drone_global"][0], m["drone_global"][1]

    # fiducial correction: shift so the Husky's pixel maps to its true position
    if a.husky_px:
        hu, hv = a.husky_px
        pred_n = dx0 + (Hs / 2 - hv) * mpp_s
        pred_e = dy0 + (hu - Ws / 2) * mpp_s
        corr_n, corr_e = m["husky"][0] - pred_n, m["husky"][1] - pred_e
        print(f"scene {mpp_s:.4f} m/px, depth {mpp_d:.3f} m/px; fiducial correction "
              f"{corr_n:+.2f} m N, {corr_e:+.2f} m E")
    else:
        corr_n = corr_e = 0.0
        print(f"scene {mpp_s:.4f} m/px, depth {mpp_d:.3f} m/px; NO fiducial (drone tilt at "
              f"capture {m.get('tilt_deg', float('nan')):.2f} deg)")

    def px_to_world(u, v, mpp, cw, ch):
        return (dx0 + (ch - v) * mpp + corr_n, dy0 + (u - cw) * mpp + corr_e)

    # height above ground from depth
    if a.ground == "plane":
        # one robust plane: fine on a flat yard, wrong on sloping ground (a lawn
        # 1.6 m below the road read as a field of "obstacles", 2026-09-24)
        ys, xs = np.mgrid[0:Hd, 0:Wd]
        A = np.c_[xs.ravel(), ys.ravel(), np.ones(Hd * Wd)]
        z = dep.ravel()
        keep = np.ones_like(z, bool)
        for _ in range(5):
            coef, *_ = np.linalg.lstsq(A[keep], z[keep], rcond=None)
            keep = (z - A @ coef) > -0.4
        ground = (A @ coef).reshape(Hd, Wd)
    else:
        # local ground: grey OPENING of the height map (-depth). Erosion then
        # dilation with a flat window reproduces a linear slope exactly and
        # removes anything narrower than the window -- trees, sheds, vehicles.
        # (A windowed low-percentile ground failed: it takes the bottom of the
        # slope, so everything uphill read as raised.)
        from scipy.ndimage import grey_opening
        win = max(5, int(round(a.ground_window_m / mpp_d)) | 1)
        ground = -grey_opening(-dep.astype(float), size=(win, win))
    hgt = ground - dep

    # world grid covering the scene footprint
    n_hi, e_lo = px_to_world(0, 0, mpp_s, Ws / 2, Hs / 2)
    n_lo, e_hi = px_to_world(Ws, Hs, mpp_s, Ws / 2, Hs / 2)
    gn = np.arange(n_hi, n_lo, -GRID)
    ge = np.arange(e_lo, e_hi, GRID)
    NN, EE = np.meshgrid(gn, ge, indexing="ij")

    def world_to_px(n, e, mpp, cw, ch):
        return (cw + (e - dy0 - corr_e) / mpp, ch - (n - dx0 - corr_n) / mpp)

    us, vs = world_to_px(NN, EE, mpp_s, Ws / 2, Hs / 2)
    ud, vd = world_to_px(NN, EE, mpp_d, Wd / 2, Hd / 2)
    ui = np.clip(us.astype(int), 0, Ws - 1); vi = np.clip(vs.astype(int), 0, Hs - 1)
    udi = np.clip(ud.astype(int), 0, Wd - 1); vdi = np.clip(vd.astype(int), 0, Hd - 1)
    height = hgt[vdi, udi]
    col = rgb[vi, ui]
    r, g, b = col[..., 0], col[..., 1], col[..., 2]
    bright = col.mean(axis=-1)
    sat = col.max(axis=-1) - col.min(axis=-1)

    cls = np.full(NN.shape, 3, np.uint8)
    cls[(bright > 140) & (sat < 40)] = 0
    cls[(g > r + 4) & (g > b + 8) & (bright < 170)] = 1
    cls[(r > g + 6) & (g > b + 4) & (sat >= 25) & (bright < 190)] = 2

    known = np.isfinite(height) & (ud >= 0) & (ud < Wd) & (vd >= 0) & (vd < Hd)
    obstacle = (height > a.obstacle_height) | ~known
    # clearance: distance (m) from each cell to the nearest obstacle cell
    from scipy.ndimage import distance_transform_edt
    clearance = distance_transform_edt(~obstacle) * GRID
    tall = (height > (a.drone_agl - 2.0)) | ~known
    tall_clear = distance_transform_edt(~tall) * GRID
    clearance[~known] = np.nan
    tall_clear[~known] = np.nan
    np.savez_compressed(a.dir / "plan_grid.npz", north=gn, east=ge, obstacle=obstacle,
                        clearance=clearance, height=height, surface=cls,
                        tall_clearance=tall_clear)

    frac = {CLASS_NAMES[k]: float(np.mean(cls[~obstacle] == k)) for k in CLASS_NAMES}
    print("surface share of free ground: " +
          ", ".join(f"{k} {100 * v:.0f}%" for k, v in frac.items()))

    # render
    img = np.zeros(NN.shape + (3,), np.uint8)
    for k, c in CLASS_RGB.items():
        img[cls == k] = c
    near = (~obstacle) & (clearance < a.husky_clearance)
    img[near] = (img[near] * 0.5 + np.array([230, 150, 40]) * 0.5).astype(np.uint8)
    img[obstacle] = (200, 30, 30)
    scale = 3
    pil = Image.fromarray(img).resize((img.shape[1] * scale, img.shape[0] * scale), Image.NEAREST)
    dr = ImageDraw.Draw(pil)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    except OSError:
        font = ImageFont.load_default()

    def w2p(n, e):
        return ((e - ge[0]) / GRID * scale, (gn[0] - n) / GRID * scale)

    for n in range(int(math.ceil(gn[-1] / 10) * 10), int(gn[0]) + 1, 10):
        y = w2p(n, ge[0])[1]
        dr.line([(0, y), (pil.width, y)], fill=(255, 255, 255), width=1)
        dr.text((3, y + 2), f"x={n}", fill=(255, 255, 0), font=font)
    for e in range(int(math.ceil(ge[0] / 10) * 10), int(ge[-1]) + 1, 10):
        x = w2p(gn[0], e)[0]
        dr.line([(x, 0), (x, pil.height)], fill=(255, 255, 255), width=1)
        dr.text((x + 2, 3), f"y={e}", fill=(255, 255, 0), font=font)
    if a.husky_px:
        hx, hy = w2p(m["husky"][0], m["husky"][1])
        dr.ellipse([hx - 7, hy - 7, hx + 7, hy + 7], outline=(0, 0, 255), width=3)
        dr.text((hx + 9, hy - 8), "Husky", fill=(0, 0, 255), font=font)

    if a.routes:
        routes = json.loads(a.routes.read_text())
        print(f"\n{'route':<10}{'len':>6}{'min clr':>9}{'drone clr':>11}  surfaces along the line")
        for rt in routes:
            (n0, e0), (n1, e1) = rt["start"], rt["end"]
            L = math.hypot(n1 - n0, e1 - e0)
            k = max(2, int(L / 0.25))
            ns = np.linspace(n0, n1, k); es = np.linspace(e0, e1, k)
            ii = np.clip(((gn[0] - ns) / GRID).astype(int), 0, len(gn) - 1)
            jj = np.clip(((es - ge[0]) / GRID).astype(int), 0, len(ge) - 1)
            inside = ((ns <= gn[0]) & (ns >= gn[-1]) & (es >= ge[0]) & (es <= ge[-1]))
            clr = float(clearance[ii, jj].min())
            # drone flies 4 m ahead along the line at drone_agl
            hd = math.atan2(e1 - e0, n1 - n0)
            nd = ns + 4 * math.cos(hd); ed = es + 4 * math.sin(hd)
            iid = np.clip(((gn[0] - nd) / GRID).astype(int), 0, len(gn) - 1)
            jjd = np.clip(((ed - ge[0]) / GRID).astype(int), 0, len(ge) - 1)
            dclr = float(tall_clear[iid, jjd].min())
            mix = {CLASS_NAMES[c]: float(np.mean(cls[ii, jj] == c)) for c in CLASS_NAMES}
            route_gate = validate_sampled_line(np.c_[((gn[0]-ns)/GRID).astype(int), ((es-ge[0])/GRID).astype(int)],
                np.where(known, 0., np.nan), blocked=obstacle, layers={'clearance_m': clearance},
                min_clearance_m=a.husky_clearance,
                research_fallback='simulation survey diagnostic; no physical tilt layer')
            drone_gate = validate_sampled_line(np.c_[((gn[0]-nd)/GRID).astype(int), ((ed-ge[0])/GRID).astype(int)],
                np.where(known, 0., np.nan), layers={'clearance_m': tall_clear}, min_clearance_m=a.drone_clearance)
            drone_inside = (nd <= gn[0]) & (nd >= gn[-1]) & (ed >= ge[0]) & (ed <= ge[-1])
            ok = route_gate.is_feasible and drone_gate.is_feasible and inside.all() and drone_inside.all() and np.isfinite(clr) and np.isfinite(dclr) and clr >= a.husky_clearance and dclr >= a.drone_clearance
            rt.update(feasibility=route_gate.as_dict(), drone_feasibility=drone_gate.as_dict(), navigation_authorized=False, research_fallback='simulation survey diagnostic only; physical tilt unavailable', length_m=round(L, 1), min_clearance_m=round(clr, 2),
                      drone_clearance_m=round(dclr, 2), in_map=bool(inside.all()),
                      surface_mix={k: round(v, 2) for k, v in mix.items()}, ok=bool(ok))
            print(f"{rt['name']:<10}{L:6.1f}{clr:9.2f}{dclr:11.2f}  "
                  + " ".join(f"{k.split('/')[0]}:{int(100 * v)}%" for k, v in mix.items() if v > 0.02)
                  + ("" if ok else "   <-- REJECT"))
            p0, p1 = w2p(n0, e0), w2p(n1, e1)
            dr.line([p0, p1], fill=(0, 90, 255) if ok else (255, 0, 255), width=4)
            dr.ellipse([p0[0] - 5, p0[1] - 5, p0[0] + 5, p0[1] + 5], fill=(0, 200, 255))
            dr.text((p0[0] + 6, p0[1] + 4), rt["name"], fill=(0, 0, 0), font=font)
        (a.dir / "routes_checked.json").write_text(json.dumps(routes, indent=2))
    pil.save(a.dir / "plan_map.png")
    print(f"\nwrote {a.dir / 'plan_map.png'}  ({pil.width}x{pil.height}); "
          f"map spans x {gn[-1]:.1f}..{gn[0]:.1f}, y {ge[0]:.1f}..{ge[-1]:.1f}")


if __name__ == "__main__":
    main()
