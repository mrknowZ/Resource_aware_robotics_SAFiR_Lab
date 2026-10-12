#!/usr/bin/env python3
"""Measured roughness along cost-map test drives: straight vs planned path (simulation).

For each capture: Mz in consecutive windows of --window-m along the driven track (scripts/check_capture.py
segment_stats: genuine IMU updates, 100 Hz resampling, label-default Welch, 1-15 Hz, Mz = ln(1 + band power)),
the region of each window's midpoint (strip surface from the layout, 'gap' inside the track box, 'outside'), and
the cost map's predicted Mz at that point. The first and last window (start and stop) are excluded.

Per drive: length, measured Mz x m (sum of window Mz x window length), mean Mz, measured and predicted Mz per
region, gates (check.json written by tt_capture_run / rae check), path-following error (metadata.json).

Inputs : capture folders, the layout, a costmap.npz (prediction along the drive).
Outputs: <out>/drive_test_summary.json and DRIVES.md (tables). Plots: --figure under .venv-terrain is not
         possible here (this needs herculesvenv for check_capture's imports), so plot from the JSON.
Interpreter: /home/holetown/hercules_ws/herculesvenv/bin/python (offline; opens no simulator connection).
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
import statistics
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
from check_capture import segment_stats, track_distance  # noqa: E402
sys.path.insert(0, str(REPO))
from ml.terrain_costs.labels import compute_momega, compute_mp_sim  # noqa: E402


def _inside(n, e, poly):
    """Point-in-polygon (ray casting) in (N, E); same result as a bounding box for axis-aligned strips, and correct for
    rotated ones (the RA01 road sections of 2026-10-01)."""
    hit = False
    for (n1, e1), (n2, e2) in zip(poly, poly[1:] + poly[:1]):
        if (e1 > e) != (e2 > e) and n < n1 + (e - e1) * (n2 - n1) / (e2 - e1):
            hit = not hit
    return hit


def region_of(n, e, layout):
    for s in layout["strips"]:
        if _inside(n, e, s["polygon_ne_m"]):
            return s["surface"]
    allp = [p for s in layout["strips"] for p in s["polygon_ne_m"]]
    if min(p[0] for p in allp) <= n <= max(p[0] for p in allp) and min(p[1] for p in allp) <= e <= max(p[1] for p in allp):
        return "gap"
    return "outside"


def analyze(cap, layout, cmap, grid, window_m):
    pose = np.loadtxt(cap / "Husky1/pose_world_frame.txt", ndmin=2)
    imu = np.loadtxt(cap / "Husky1/imu.txt", ndmin=2)
    s_pose = track_distance(pose)
    upd = imu[np.r_[True, np.any(np.diff(imu[:, 1:], axis=0) != 0, axis=1)]]
    s_upd = np.interp(upd[:, 0], pose[:, 0], s_pose)
    x0, y0, cell, rows, cols = grid
    # 2026-10-02 (paper Fig. 5 with all three metrics): Momega and Mp_sim per window, unsmoothed (each window alone),
    # with the label code's own functions. Mp_sim needs Husky1/control.txt (captures since 2026-10-01), else None.
    t_pose = pose[:, 0]
    ctl_file = cap / "Husky1/control.txt"
    ctl = np.loadtxt(ctl_file, ndmin=2) if ctl_file.exists() else None
    wins, x = [], window_m                      # skip the first window (start from standstill)
    while x + 2 * window_m <= s_pose[-1] + 1e-9:  # and the last (final stop)
        st = segment_stats(upd, s_upd, x, x + window_m)
        mid = x + window_m / 2
        n, e = float(np.interp(mid, s_pose, pose[:, 1])), float(np.interp(mid, s_pose, pose[:, 2]))
        r, c = int((n - y0) // cell), int((e - x0) // cell)
        pred = float(cmap[r, c]) if 0 <= r < rows and 0 <= c < cols and np.isfinite(cmap[r, c]) else None
        ta, tb = float(np.interp(x, s_pose, t_pose)), float(np.interp(x + window_m, s_pose, t_pose))
        tm, alpha = (ta + tb) / 2, (tb - ta) / 2
        mo = compute_momega(upd[:, 4], upd[:, 5], upd[:, 0], alpha, [tm], smooth=False)
        mo = float(np.ravel(mo)[0]) if np.isfinite(np.ravel(mo)[0]) else None
        mp = None
        if ctl is not None:
            v = compute_mp_sim(ctl[:, 9], ctl[:, 8], ctl[:, 0], alpha, [tm], smooth=False)
            mp = float(np.ravel(v)[0]) if np.isfinite(np.ravel(v)[0]) else None
        wins.append({"start_m": round(x, 2), "end_m": round(x + window_m, 2), "mid_ne": [round(n, 2), round(e, 2)],
                     "region": region_of(n, e, layout), "Mz": st.get("Mz"), "n_updates": st["n"],
                     "speed_m_s": st.get("mean_speed_m_s"), "pred_Mz": pred, "note": st.get("note"),
                     "Momega": mo, "Mp_sim": mp})
        x += window_m
    meta = json.loads((cap / "metadata.json").read_text())
    chk = json.loads((cap / "check.json").read_text()) if (cap / "check.json").exists() else {}
    route = json.loads((cap / "route.json").read_text()) if (cap / "route.json").exists() else {}
    good = [w for w in wins if w["Mz"] is not None]
    regions = {}
    for w in good:
        regions.setdefault(w["region"], []).append(w)
    return {"capture": str(cap.relative_to(REPO)), "path_name": route.get("path_name") or meta.get("path", {}).get("path_name"),
            "track_length_m": round(float(s_pose[-1]), 2), "windows": wins, "n_windows": len(good),
            "measured_Mz_x_m": round(sum(w["Mz"] for w in good) * window_m, 3),
            "measured_mean_Mz": round(statistics.fmean(w["Mz"] for w in good), 4) if good else None,
            "predicted_Mz_x_m": round(sum(w["pred_Mz"] for w in good if w["pred_Mz"] is not None) * window_m, 3),
            "measured_Momega_x_m": (round(sum(w["Momega"] for w in good) * window_m, 3)
                                    if good and all(w["Momega"] is not None for w in good) else None),
            "measured_Mp_sim_total": (round(sum(w["Mp_sim"] for w in good), 3)
                                      if good and all(w["Mp_sim"] is not None for w in good) else None),
            "by_region": {k: {"windows": len(v), "length_m": len(v) * window_m,
                              "measured_mean_Mz": round(statistics.fmean(w["Mz"] for w in v), 4),
                              "predicted_mean_Mz": (round(statistics.fmean(p), 4) if (p := [w["pred_Mz"] for w in v
                                                    if w["pred_Mz"] is not None]) else None)} for k, v in regions.items()},
            "gate_failures": chk.get("gate_failures"), "stuck": meta.get("stuck"),
            "path": {k: meta.get("path", {}).get(k) for k in ("completed", "cross_track_max_m", "cross_track_mean_m",
                                                               "path_length_m")}}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("captures", nargs="+", type=Path)
    ap.add_argument("--layout", type=Path, default=REPO / "results/20260926_test_track_heldout/layout.json")
    ap.add_argument("--costmap", type=Path, default=REPO / "results/20260930_costmap_heldout/seed0/dinov2/costmap.npz")
    ap.add_argument("--window-m", type=float, default=3.0, help="3 m at 0.9 m/s is ~3.3 s, longer than one 2.56 s "
                    "Welch segment (2 m windows are flagged unreliable by check_capture)")
    ap.add_argument("--out", type=Path, required=True)
    add_overwrite_argument(ap)
    a = ap.parse_args()
    guard_outputs([a.out], overwrite=a.overwrite)
    layout = json.loads(a.layout.read_text())
    z = np.load(a.costmap, allow_pickle=False)
    drives = [analyze(c.resolve(), layout, z["mean"], z["grid"], a.window_m) for c in a.captures]
    a.out.mkdir(parents=True, exist_ok=True)
    summary = {"window_m": a.window_m, "layout": str(a.layout), "costmap": str(a.costmap),
               "method": "check_capture.segment_stats per window; first and last window excluded", "drives": drives}
    (a.out / "drive_test_summary.json").write_text(json.dumps(summary, indent=1))
    lines = ["| Capture | Path | Length (m) | Windows | Measured Mz × m | Predicted Mz × m | Mean Mz | Gates | Path error max (m) |",
             "|---|---|---|---|---|---|---|---|---|"]
    for d in drives:
        lines.append(f"| `{Path(d['capture']).name}` | {d['path_name']} | {d['track_length_m']} | {d['n_windows']} | "
                     f"{d['measured_Mz_x_m']} | {d['predicted_Mz_x_m']} | {d['measured_mean_Mz']} | "
                     f"{'PASS' if not d['gate_failures'] else d['gate_failures']} | {d['path']['cross_track_max_m']} |")
    lines += ["", "| Capture | Region | Windows | Measured mean Mz | Predicted mean Mz |", "|---|---|---|---|---|"]
    for d in drives:
        for k, v in sorted(d["by_region"].items()):
            lines.append(f"| `{Path(d['capture']).name}` | {k} | {v['windows']} | {v['measured_mean_Mz']} | {v['predicted_mean_Mz']} |")
    (a.out / "DRIVES.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
