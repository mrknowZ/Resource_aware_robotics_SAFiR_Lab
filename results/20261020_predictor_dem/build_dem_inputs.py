#!/usr/bin/env python3
"""Height-map input for predictor f: one DEM patch per 2.5 m segment, next to the UAV image patch (SIMULATION, 2026-10-20).

DEM = results/20261015_explorer/world.npz `elev` (pre-drive 80 m survey depth, trees removed; validated 4-8 cm RMSE).
Patch = the image patch's footprint (results/20261015_predictor/build_inputs.py): 4 m x 4 m centred on the segment
midpoint, travel direction up, 16 x 16 cells at 0.25 m, bilinear, heights relative to the patch mean.
Features: grade along travel (deg, + uphill), |cross slope| (deg), roughness (RMS plane residual, m), relief (m).
A patch with any NaN cell (outside the survey) is kept as NaN and dropped by the evaluation; no gap filling.
Outputs (this folder): dem_features.npz (seg_id, dem4, names, patches), dem_features.csv, dem_check.json
Run: .venv-terrain/bin/python results/20261020_predictor_dem/build_dem_inputs.py
"""
import csv
import json
import math
from pathlib import Path

import numpy as np
from scipy.ndimage import map_coordinates

OUT = Path(__file__).resolve().parent
REPO = OUT.parents[1]
LAKE = REPO / "results/20261014_sim_readings/lake"
WORLD = REPO / "results/20261015_explorer/world.npz"
PATCH_M, N = 4.0, 16
NAMES = ["grade_along_deg", "cross_slope_abs_deg", "rough_m", "relief_m"]


def dem_patch(w, n, e, yaw):
    """Rows run from front (travel direction, top) to back; columns from left to right."""
    res = w["north"][1] - w["north"][0]
    s = (np.arange(N) + 0.5) * PATCH_M / N - PATCH_M / 2
    fwd, rgt = np.meshgrid(s[::-1], s, indexing="ij")
    dn, de = math.cos(yaw), math.sin(yaw)                     # yaw from north toward east
    pn, pe = n + fwd * dn - rgt * de, e + fwd * de + rgt * dn
    z = map_coordinates(w["elev"], [(pn - w["north"][0]) / res, (pe - w["east"][0]) / res], order=1, cval=np.nan)
    return z - np.mean(z), fwd, rgt


def features(z, fwd, rgt):
    if not np.isfinite(z).all():
        return [np.nan] * len(NAMES)
    A = np.c_[fwd.ravel(), rgt.ravel(), np.ones(z.size)]
    c, *_ = np.linalg.lstsq(A, z.ravel(), rcond=None)
    resid = z.ravel() - A @ c
    return [math.degrees(math.atan(c[0])), abs(math.degrees(math.atan(c[1]))),
            float(np.sqrt(np.mean(resid ** 2))), float(np.ptp(z))]


def main():
    w = dict(np.load(WORLD))
    lanes = {l["lane"]: l for l in json.loads((LAKE / "lanes.json").read_text())["lanes"]}
    segs = list(csv.DictReader((LAKE / "readings_segments.csv").open()))
    ids, F, P, rows = [], [], [], []
    for s in segs:
        l = lanes[s["lane"]]
        yaw = math.atan2(l["end"][1] - l["start"][1], l["end"][0] - l["start"][0])
        z, fwd, rgt = dem_patch(w, float(s["in_n_mid"]), float(s["in_e_mid"]), yaw)
        f = features(z, fwd, rgt)
        sid = f"{s['drive']}_k{int(s['k']):02d}"
        ids.append(sid); F.append(f); P.append(z.astype(np.float32))
        rows.append({"seg_id": sid, **dict(zip(NAMES, f)), "out_grade_deg_measured": s["out_grade_deg"],
                     "phase": s["phase"]})
    F = np.array(F)
    ok = np.isfinite(F).all(1)
    print(f"segments {len(F)}, DEM patch complete {ok.sum()}, outside survey (NaN) {(~ok).sum()}")
    # sanity check: DEM grade vs measured grade (cruise segments only; measured grade is an output, never an input)
    meas = np.array([float(r["out_grade_deg_measured"] or "nan") for r in rows])
    cr = np.array([r["phase"] == "cruise" for r in rows]) & ok & np.isfinite(meas)
    d = F[cr, 0] - meas[cr]
    check = {"n_segments": len(F), "n_complete": int(ok.sum()), "n_cruise_checked": int(cr.sum()),
             "corr_grade_dem_vs_measured": float(np.corrcoef(F[cr, 0], meas[cr])[0, 1]),
             "rmse_grade_deg": float(np.sqrt(np.mean(d ** 2))), "bias_grade_deg": float(d.mean()),
             "feature_mean": dict(zip(NAMES, np.nanmean(F, 0).tolist())),
             "feature_sd": dict(zip(NAMES, np.nanstd(F, 0).tolist()))}
    print(json.dumps(check, indent=1))
    (OUT / "dem_check.json").write_text(json.dumps(check, indent=1))
    np.savez_compressed(OUT / "dem_features.npz", seg_id=np.array(ids), dem4=F, names=np.array(NAMES),
                        patches=np.stack(P), note="DEM patch 4 m travel-up 16x16 @0.25 m, relative heights (m)")
    with (OUT / "dem_features.csv").open("w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0])); wr.writeheader(); wr.writerows(rows)


if __name__ == "__main__":
    main()
