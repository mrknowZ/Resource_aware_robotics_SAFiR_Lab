#!/usr/bin/env python3
"""OFFLINE: find straight, obstacle-free, uniform slopes on RA01 for the power-model SLOPE TEST (2026-10-03).

Reads only EXISTING drone survey depth images (experiments/*survey*/*/top_depth.npy + top_meta.json). Never talks to
the simulator. Output: candidate drive corridors (start/end N,E in session NED, heading, slope) for
results/20261003_power_model/VALIDATION_PLAN.md (slope test) and run_slope_test.sh.

Method (per survey)
  1. DepthPlanar camera '3' = AirSim default 256 x 144, 90 deg horizontal FOV, square pixels (knowledge base
     simulator.md, "Depth geometry"). Nadir camera (logged tilt 0.09-0.32 deg) -> relative ground height up = -depth;
     the camera tilt adds at most that many degrees of apparent slope (reported per candidate as `tilt_bias_deg`).
  2. Raised objects (trees, posts, rocks, the fence, the raised 'purple line') are found with
     ml.costmap.costmap.depth_heights (the planner's own method, 8 m opening window): points > --raised m above the
     local ground are obstacles.
  3. Points are binned into a regular grid of --cell m (mean height; a cell is blocked if any point in it is raised).
  4. For every grid cell and heading (0..165 deg, 15 deg steps, both directions are the same corridor) a corridor of
     --length m x --width m is taken; it is kept only if every cell is valid and unblocked and it lies --edge m inside
     the image. A line h = a + b s and a quadratic are fitted: slope = atan(b), residual RMS (bumpiness) and the change
     of grade along the corridor (2 c L, from the quadratic) must be small (uniform slope).
  5. Non-maximum suppression (--nms m) keeps distinct sites; candidates are ranked by |slope|.

Usable for the power test: |slope| >= --min-slope, RMS <= --max-rms, |grade change| <= --max-grade-change, and the
survey was REACHED at working altitude (top_meta 'reached' true, or a 2026-09-24 survey of the spawn area); 120 m
surveys are flagged `alt_ok: false` (the drone must still be able to reach the site at <= 60 m: BlockingVolume_1).

Usage (any interpreter with numpy; repo root):
  python3 results/20261003_power_model/validation/find_slopes.py --out results/20261003_power_model/validation/slope_sites
"""
import argparse
import glob
import json
import math
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from ml.costmap.costmap import depth_heights  # noqa: E402


def survey_points(depth_path, meta):
    d = np.load(depth_path).astype(float)
    cn, ce = meta["drone_global"][0], meta["drone_global"][1]     # true camera position (reached or not)
    e, n, h_raised, steep = depth_heights(d, (ce, cn), math.radians(meta.get("yaw_deg", 0.0)), 90.0)
    # relative ground height (up) of the same finite pixels, same order as depth_heights' outputs
    ok = np.isfinite(d) & (d > 0) & (d < 1e4)
    up = -d[ok]
    px_m = float(np.median(d[ok])) / 128.0
    return n, e, up, h_raised, px_m, (cn, ce)


def grid(n, e, up, raised, cell, raised_m):
    n0, e0 = n.min(), e.min()
    i = ((n - n0) / cell).astype(int); j = ((e - e0) / cell).astype(int)
    H, W = i.max() + 1, j.max() + 1
    s = np.zeros((H, W)); c = np.zeros((H, W)); blk = np.zeros((H, W), bool)
    np.add.at(s, (i, j), up); np.add.at(c, (i, j), 1)
    np.logical_or.at(blk, (i, j), raised > raised_m)
    h = np.where(c > 0, s / np.maximum(c, 1), np.nan)
    return h, blk, n0, e0


def corridors(h, blk, n0, e0, cell, length, width, edge_cells, step):
    H, W = h.shape
    out = []
    half_l, half_w = length / 2, width / 2
    s_samp = np.arange(-half_l, half_l + 1e-9, cell / 2)
    w_samp = np.arange(-half_w, half_w + 1e-9, cell / 2)
    ci_all, cj_all = np.meshgrid(np.arange(0, H, step), np.arange(0, W, step), indexing="ij")
    ci_all, cj_all = ci_all.ravel(), cj_all.ravel()
    for hd in range(0, 180, 15):
        ps = math.radians(hd)
        un, ue = math.cos(ps), math.sin(ps)            # along-track (N, E)
        vn, ve = -ue, un                               # cross-track
        ss, ww = np.meshgrid(s_samp, w_samp)
        sv = ss.ravel()
        dn = (ss * un + ww * vn).ravel(); de = (ss * ue + ww * ve).ravel()
        ii = np.round(ci_all[:, None] + dn[None] / cell).astype(int)
        jj = np.round(cj_all[:, None] + de[None] / cell).astype(int)
        inside = (ii.min(1) >= edge_cells) & (jj.min(1) >= edge_cells) & (ii.max(1) < H - edge_cells) \
            & (jj.max(1) < W - edge_cells)
        ii, jj, ci, cj = ii[inside], jj[inside], ci_all[inside], cj_all[inside]
        if not len(ci):
            continue
        hv = h[ii, jj]
        ok = np.isfinite(hv).all(1) & ~blk[ii, jj].any(1)
        hv, ci, cj = hv[ok], ci[ok], cj[ok]
        if not len(ci):
            continue
        X1 = np.stack([np.ones_like(sv), sv], 1); X2 = np.stack([np.ones_like(sv), sv, sv ** 2], 1)
        c1 = hv @ np.linalg.pinv(X1).T; c2 = hv @ np.linalg.pinv(X2).T
        rms = np.sqrt(np.mean((hv - c1 @ X1.T) ** 2, 1))
        for k in range(len(ci)):
            out.append({"ci": int(ci[k]), "cj": int(cj[k]), "heading_deg": hd,
                        "slope_deg": math.degrees(math.atan(c1[k, 1])), "rms_m": float(rms[k]),
                        "grade_change": float(2 * c2[k, 2] * length),
                        "centre_ne": [float(n0 + (ci[k] + 0.5) * cell), float(e0 + (cj[k] + 0.5) * cell)]})
    return out


def slope_on_grid(g, centre_ne, heading_deg, length, width, raised_ok=False):
    """Slope (deg, rising along heading) of the same corridor on another survey's grid, or None if not covered."""
    h, blk, n0, e0, cell = g
    ps = math.radians(heading_deg)
    s = np.arange(-length / 2, length / 2 + 1e-9, cell / 2); w = np.arange(-width / 2, width / 2 + 1e-9, cell / 2)
    ss, ww = np.meshgrid(s, w)
    nn = centre_ne[0] + ss * math.cos(ps) - ww * math.sin(ps); ee = centre_ne[1] + ss * math.sin(ps) + ww * math.cos(ps)
    ii = np.floor((nn - n0) / cell).astype(int); jj = np.floor((ee - e0) / cell).astype(int)
    if ii.min() < 0 or jj.min() < 0 or ii.max() >= h.shape[0] or jj.max() >= h.shape[1]:
        return None
    hv = h[ii, jj]
    if not np.isfinite(hv).all() or (blk[ii, jj].any() and not raised_ok):
        return None
    return math.degrees(math.atan(np.polyfit(ss.ravel(), hv.ravel(), 1)[0]))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--surveys", nargs="*", default=None, help="top_meta.json files (default: all experiments/*survey*)")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--length", type=float, default=16.0, help="corridor length, m (12 m test segment + 2 m each end)")
    ap.add_argument("--width", type=float, default=2.0, help="corridor width, m (Husky ~0.7 m + margin)")
    ap.add_argument("--cell", type=float, default=1.0)
    ap.add_argument("--raised", type=float, default=0.2, help="m above local ground = obstacle")
    ap.add_argument("--edge", type=float, default=6.0, help="m kept clear of the image edge")
    ap.add_argument("--min-slope", type=float, default=3.0)
    ap.add_argument("--max-rms", type=float, default=0.06)
    ap.add_argument("--max-grade-change", type=float, default=0.03, help="|change of tan(slope)| over the corridor")
    ap.add_argument("--nms", type=float, default=10.0)
    ap.add_argument("--top", type=int, default=6, help="candidates kept per survey")
    a = ap.parse_args()
    metas = a.surveys or sorted(glob.glob(str(REPO / "experiments/*survey*/*/top_meta.json")))
    a.out.mkdir(parents=True, exist_ok=True)
    allc, per, grids = [], {}, {}
    for mp in metas:
        mp = Path(mp)
        meta = json.loads(mp.read_text())
        if "SHORT_not_reached" in str(mp):
            continue
        try:
            n, e, up, raised, px_m, ctr = survey_points(mp.with_name("top_depth.npy"), meta)
        except ValueError as ex:
            print(f"skip {mp}: {ex}"); continue
        cell = max(a.cell, 1.5 * px_m)
        h, blk, n0, e0 = grid(n, e, up, raised, cell, a.raised)
        grids[f"{mp.parent.parent.name}/{mp.parent.name}"] = (h, blk, n0, e0, cell)
        cands = corridors(h, blk, n0, e0, cell, a.length, a.width, int(math.ceil(a.edge / cell)), 1)
        good = [c for c in cands if abs(c["slope_deg"]) >= a.min_slope and c["rms_m"] <= a.max_rms
                and abs(c["grade_change"]) <= a.max_grade_change]
        good.sort(key=lambda c: -abs(c["slope_deg"]))
        kept = []
        for c in good:
            if all(math.dist(c["centre_ne"], k["centre_ne"]) > a.nms for k in kept):
                kept.append(c)
            if len(kept) >= a.top:
                break
        name = f"{mp.parent.parent.name}/{mp.parent.name}"
        reached = meta.get("reached")
        alt = float(meta["alt_above_husky"])
        flat_all = [abs(c["slope_deg"]) for c in cands]
        per[name] = {"centre_ne": [round(ctr[0], 2), round(ctr[1], 2)], "alt_m": round(alt, 1), "reached": reached,
                     "cell_m": round(cell, 2), "n_corridors": len(cands), "n_good": len(good),
                     "max_abs_slope_any_deg": round(max(flat_all), 2) if flat_all else None}
        for c in kept:
            hd = math.radians(c["heading_deg"])
            cn, ce = c["centre_ne"]; L = a.length / 2
            up_sign = 1 if c["slope_deg"] > 0 else -1           # +slope = rising along +heading
            uphill_hd = c["heading_deg"] if up_sign > 0 else (c["heading_deg"] + 180) % 360
            uh = math.radians(uphill_hd)
            rec = {"survey": name, "survey_alt_m": round(alt, 1), "survey_reached": reached,
                   "alt_ok": alt <= 65.0, "centre_ne": [round(cn, 2), round(ce, 2)],
                   "uphill_heading_deg": uphill_hd, "_hd": c["heading_deg"], "_sl": c["slope_deg"], "abs_slope_deg": round(abs(c["slope_deg"]), 2),
                   "rms_m": round(c["rms_m"], 3), "grade_change": round(c["grade_change"], 4),
                   "tilt_bias_deg": round(float(meta.get("tilt_deg", float("nan"))), 2),
                   "uphill_start_ne": [round(cn - L * math.cos(uh), 2), round(ce - L * math.sin(uh), 2)],
                   "uphill_end_ne": [round(cn + L * math.cos(uh), 2), round(ce + L * math.sin(uh), 2)]}
            allc.append(rec)
        print(f"{name:45s} alt {alt:5.1f} reached {reached!s:5s} corridors {len(cands):6d} good {len(good):5d} "
              f"max|slope| {per[name]['max_abs_slope_any_deg']}")
    for r in allc:                     # same corridor seen by other surveys: independent check of the slope
        other = {}
        for name, g in grids.items():
            if name == r["survey"]:
                continue
            v = slope_on_grid(g, r["centre_ne"], r["_hd"], a.length, a.width)
            if v is not None:
                other[name] = round(abs(v) if np.sign(v) == np.sign(r["_sl"]) else -abs(v), 2)
        r["other_surveys_slope_deg"] = other
        r["n_agree"] = sum(abs(v - r["abs_slope_deg"]) <= 1.0 for v in other.values())
    for r in allc:
        r.pop("_hd"); r.pop("_sl")
    allc.sort(key=lambda r: (not r["alt_ok"], -r["n_agree"], -r["abs_slope_deg"]))
    (a.out / "slope_candidates.json").write_text(json.dumps({
        "what": "OFFLINE slope candidates from existing survey depth (no simulator contact). Session NED.",
        "params": {k: getattr(a, k) for k in ("length", "width", "cell", "raised", "edge", "min_slope", "max_rms",
                                              "max_grade_change", "nms")},
        "surveys": per, "candidates": allc}, indent=1))
    lines = ["# Slope candidates (offline, from existing survey depth)", "",
             f"Corridor {a.length:g} m x {a.width:g} m, no point raised > {a.raised} m, RMS <= {a.max_rms} m, "
             f"|grade change| <= {a.max_grade_change}, |slope| >= {a.min_slope} deg. Session NED (m).", "",
             "`other surveys` = |slope| of the same corridor in other surveys that cover it (obstacle-free there); "
             "negative = opposite sign. `agree` = how many are within 1 deg.", "",
             "| survey | alt m | reached | centre N,E | uphill hdg | slope deg | RMS m | grade chg | uphill start -> end "
             "| other surveys | agree |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in allc:
        lines.append(f"| {r['survey']} | {r['survey_alt_m']} | {r['survey_reached']} | {r['centre_ne']} | "
                     f"{r['uphill_heading_deg']} | {r['abs_slope_deg']} | {r['rms_m']} | {r['grade_change']} | "
                     f"{r['uphill_start_ne']} -> {r['uphill_end_ne']} | "
                     f"{', '.join(f'{k.split(chr(47))[1]} {v}' for k, v in r['other_surveys_slope_deg'].items())} | "
                     f"{r['n_agree']} |")
    (a.out / "SLOPE_CANDIDATES.md").write_text("\n".join(lines) + "\n")
    print(f"{len(allc)} candidates -> {a.out}/slope_candidates.json, SLOPE_CANDIDATES.md")


if __name__ == "__main__":
    main()
