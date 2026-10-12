#!/usr/bin/env python3
"""Search a planning grid for the best straight routes instead of guessing them.

Samples many straight lines of a given length range over a plan_grid.npz
(written by scripts/plan_routes_from_topview.py), keeps those whose whole length
is at least --clearance from any obstacle, whose drone line (--lead m ahead) is
--drone-clearance from anything taller than the drone's height, and that lie
fully inside the map. Lines are then chosen greedily by clearance, rejecting any
closer than --separation m to a chosen line, so the picks cover distinct ground.

Hand-placed lines on the shrub-lined road ran 0-1.6 m from obstacles; a search
finds the centre of each corridor.

Output: routes JSON (name, start, end, clearance, surface mix) on stdout / --out.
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

CLASS = {0: "gravel/road", 1: "grass", 2: "dirt/veg", 3: "dark/other"}


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("grid", type=Path)
    ap.add_argument("--prefix", required=True)
    ap.add_argument("--n", type=int, default=30000)
    ap.add_argument("--min-len", type=float, default=30.0)
    ap.add_argument("--max-len", type=float, default=40.0)
    ap.add_argument("--clearance", type=float, default=2.5)
    ap.add_argument("--drone-clearance", type=float, default=4.0)
    ap.add_argument("--lead", type=float, default=4.0)
    ap.add_argument("--separation", type=float, default=6.0)
    ap.add_argument("--keep", type=int, default=6)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--seed", type=int, default=0)
    add_overwrite_argument(ap)
    a = ap.parse_args()
    guard_outputs([a.out] if a.out else [], overwrite=a.overwrite)

    g = np.load(a.grid)
    gn, ge = g["north"], g["east"]
    clr, tall, surf = g["clearance"], g["tall_clearance"], g["surface"]
    height = g['height']
    known = np.isfinite(height) & np.isfinite(clr) & np.isfinite(tall)
    cost = np.where(known, 0., np.nan)
    res = abs(gn[1] - gn[0])
    if not np.isfinite(res) or res <= 0:
        raise ValueError('invalid planning grid resolution')
    rng = np.random.default_rng(a.seed)

    def cells(ns, es):
        i = np.round((gn[0] - ns) / res).astype(int); j = np.round((es - ge[0]) / res).astype(int)
        ok = (i >= 0) & (i < len(gn)) & (j >= 0) & (j < len(ge))
        return i, j, ok

    cands = []
    for _ in range(a.n):
        n0 = rng.uniform(gn[-1], gn[0]); e0 = rng.uniform(ge[0], ge[-1])
        L = rng.uniform(a.min_len, a.max_len); h = rng.uniform(-math.pi, math.pi)
        n1, e1 = n0 + L * math.cos(h), e0 + L * math.sin(h)
        k = int(L / 0.5) + 1
        ns, es = np.linspace(n0, n1, k), np.linspace(e0, e1, k)
        i, j, ok = cells(ns, es)
        if not ok.all():
            continue
        feasibility = validate_sampled_line(np.c_[i,j], cost, blocked=g['obstacle'],
            layers={'clearance_m': clr}, min_clearance_m=a.clearance,
            research_fallback='simulation straight-line survey; physical tilt unavailable; no navigation authorization')
        if not feasibility.is_feasible:
            continue
        c = float(clr[i, j].min())
        if c < a.clearance:
            continue
        id_, jd, okd = cells(ns + a.lead * math.cos(h), es + a.lead * math.sin(h))
        if not okd.all() or float(tall[id_, jd].min()) < a.drone_clearance:
            continue
        drone_gate = validate_sampled_line(np.c_[id_,jd], cost,
            layers={'clearance_m': tall}, min_clearance_m=a.drone_clearance)
        if not drone_gate.is_feasible:
            continue
        s = surf[i, j]
        mix = {CLASS[q]: round(float(np.mean(s == q)), 2) for q in CLASS if np.mean(s == q) > 0.02}
        cands.append({"navigation_authorized": False, "feasibility": feasibility.as_dict(), "start": [round(n0, 2), round(e0, 2)], "end": [round(n1, 2), round(e1, 2)],
                      "length_m": round(L, 1), "min_clearance_m": round(c, 2), "surface_mix": mix,
                      "_pts": np.c_[ns, es]})
    cands.sort(key=lambda r: -r["min_clearance_m"])
    chosen = []
    for r in cands:
        if all(np.min(np.linalg.norm(r["_pts"][:, None, :] - q["_pts"][None, :, :], axis=2))
               >= a.separation for q in chosen):
            chosen.append(r)
        if len(chosen) >= a.keep:
            break
    out = []
    for k, r in enumerate(chosen, 1):
        r.pop("_pts"); r["name"] = f"{a.prefix}{k}"; out.append(r)
    print(f"{len(cands)} lines passed of {a.n} sampled; chose {len(out)}:")
    for r in out:
        print(f"  {r['name']:8s} ({r['start'][0]:7.2f},{r['start'][1]:7.2f}) -> "
              f"({r['end'][0]:7.2f},{r['end'][1]:7.2f})  {r['length_m']:5.1f} m  "
              f"clearance {r['min_clearance_m']:.2f} m  {r['surface_mix']}")
    if a.out:
        a.out.write_text(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
