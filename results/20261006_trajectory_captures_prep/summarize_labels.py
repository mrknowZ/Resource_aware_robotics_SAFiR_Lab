#!/usr/bin/env python3
"""OFFLINE: short tables of the per-segment outcome labels in labels_existing/ (no simulator).
  python3 results/20261006_trajectory_captures_prep/summarize_labels.py  -> labels_existing/label_summary.json (+ print)
Groups: planner drives (pm_*), and power-validation drives by their manifest test / controller / throttle.
Energy numbers are simulated wheel energy with status 'unvalidated' (never battery energy)."""
import csv
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent / "labels_existing"


def f(x):
    try:
        v = float(x)
        return v if np.isfinite(v) else None
    except (TypeError, ValueError):
        return None


def main():
    seg = list(csv.DictReader(open(HERE / "segments.csv")))
    drv = {r["drive"]: r for r in csv.DictReader(open(HERE / "drives.csv"))}

    def group(d):
        r = drv[d]
        if d.startswith("pm_"):
            return "planner " + ("straight" if "straight" in d else "planned")
        t, c, th = r.get("m_test", ""), r.get("m_controller", ""), r.get("m_fixed_throttle", "")
        extra = f" {r.get('m_site', '')}{'-' + r.get('m_direction', '') if t == 'slope' else ''}" if t == "slope" else ""
        rad = f" R{float(r['m_radius_m']):g}" if r.get("m_radius_m") else ""
        return f"{t}{extra}{rad} {c}{' ' + th if th else ''}".strip()

    out = {"n_drives": len(drv), "n_windows": len(seg), "phases": {}, "flags": {}, "groups": {}}
    for r in seg:
        out["phases"][r["phase"]] = out["phases"].get(r["phase"], 0) + 1
        for k in filter(None, r["flags"].split(";")):
            out["flags"][k] = out["flags"].get(k, 0) + 1
    out["windows_with_any_flag"] = sum(bool(r["flags"]) for r in seg)
    out["windows_with_energy"] = sum(f(r["E_shaft_ss_J"]) is not None for r in seg)
    out["windows_with_lidar"] = sum(f(r["d_min"]) is not None or f(r["area_new_m2"]) is not None for r in seg)
    g = defaultdict(list)
    for r in seg:
        g[group(r["drive"])].append(r)
    for name, rows in sorted(g.items()):
        full = [r for r in rows if r["phase"] in ("cruise", "start", "end")]
        def stat(key, rr=full):
            v = [f(r[key]) for r in rr if f(r[key]) is not None]
            return [round(float(np.median(v)), 3), round(float(np.min(v)), 3), round(float(np.max(v)), 3)] if v else None
        out["groups"][name] = {
            "drives": len({r["drive"] for r in rows}), "windows": len(rows),
            "stall_windows": sum(r["phase"] == "stall" for r in rows),
            "flagged": sum(bool(r["flags"]) for r in rows),
            "v_real_med_min_max": stat("v_real"), "ratio_reach": stat("ratio_reach"),
            "kappa_ref": stat("kappa_ref"), "kappa_drv": stat("kappa_drv"), "grade_deg": stat("grade_deg"),
            "tilt_max": stat("tilt_max"), "Mz": stat("Mz"), "xte_max": stat("xte_max"),
            "e_shaft_ss_J_m": stat("e_shaft_ss_J_m"),
            "e_trac_ss_J_m": stat("E_trac_ss_J") and [round(float(np.median([f(r["E_trac_ss_J"]) / (f(r["b_m"]) - f(r["a_m"])) for r in full if f(r["E_trac_ss_J"]) is not None])), 3)],
            "zero_energy_windows": sum(f(r["E_shaft_ss_J"]) == 0.0 for r in full)}
    (HERE / "label_summary.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k != "groups"}, indent=1))
    print(f"{'group':34s} dr win stall flag  v_real(med)  ratio_r  kappa_ref  grade  tilt  Mz     e_shaft J/m [med,min,max]  e_trac J/m  zeroE")
    for n, s in out["groups"].items():
        p = lambda x, i=0: f"{x[i]:.3g}" if x else "-"   # noqa: E731
        print(f"{n:34s} {s['drives']:2d} {s['windows']:3d} {s['stall_windows']:4d} {s['flagged']:4d}  {p(s['v_real_med_min_max']):>10s} "
              f"{p(s['ratio_reach']):>8s} {p(s['kappa_ref']):>9s} {p(s['grade_deg']):>6s} {p(s['tilt_max']):>5s} {p(s['Mz']):>6s}  "
              f"{str(s['e_shaft_ss_J_m']):>26s} {p(s['e_trac_ss_J_m']):>9s} {s['zero_energy_windows']:4d}")


if __name__ == "__main__":
    main()
