#!/usr/bin/env python3
"""OFFLINE: write the drive paths of the power-validation captures (no simulator contact).

  python3 results/20261003_power_model/validation/make_plans.py

Writes, next to this file:
  plans/slope_paths.json   uphill (and C4 downhill) straight paths at the slope sites of VALIDATION_PLAN.md section 3
  plans/flat_D0.json       straight east/west lanes on the bare Track D ground (session 1, before any props exist)
  plans/turns_D0.json      constant-radius circles (R 3 m and 6 m, 1.5 laps, clockwise / counter-clockwise)
  plans/bare_layout/layout.json   an EMPTY strip layout for tt_capture_run.py --layout-dir on bare ground, so route.json
                                  never claims strips that are not spawned
All paths: {"paths": {name: {"waypoints_ned": [[N, E], ...]}}} in session NED (Husky spawn frame), waypoints every
0.5 m, the format of plan_drive_paths.py read by drive_straight_capture.py --waypoints / tt_capture_run.py.
"""
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "plans"

# uphill start -> end (N, E) from slope_sites/slope_candidates.json (find_slopes.py, 16 m x 2 m corridors);
# slope = survey depth / other surveys / Track C collision grid where it covers the corridor
SLOPES = {
    "C2": {"start": (-94.54, 110.36), "end": (-79.08, 114.50), "slope_deg": "6.19 / 6.2, 5.8 / 6.48 (collision)"},
    "C1": {"start": (-71.88, 81.71), "end": (-67.74, 97.16), "slope_deg": "7.54 / 6.54, 7.2 / not covered"},
    "C4": {"start": (-85.54, 105.36), "end": (-70.08, 109.50), "slope_deg": "4.37 / 4.38, 4.06 / 4.60 (collision, half)"},
    # spare site of VALIDATION_PLAN.md section 3; replication site after the 2026-10-06 amendment (C1 stalls at 0.15)
    "B": {"start": (32.1, 83.21), "end": (32.1, 99.21), "slope_deg": "6.81 / 6.76 (E150)"},
}
D0_CENTRE = (-290.0, 80.5)          # Track D site (flat 0.6 deg, bumps 0.01 m: results/20261002_third_location/ground_slope.json)


def line(a, b, step=0.5):
    L = math.dist(a, b); n = max(2, int(round(L / step)) + 1)
    return [[round(a[0] + (b[0] - a[0]) * k / (n - 1), 3), round(a[1] + (b[1] - a[1]) * k / (n - 1), 3)] for k in range(n)]


def circle(c, R, laps=1.5, cw=True, step=0.5):
    n = int(round(2 * math.pi * R * laps / step)) + 1
    pts = []
    for k in range(n):
        ph = math.pi + (1 if cw else -1) * 2 * math.pi * laps * k / (n - 1)   # start at the south point
        pts.append([round(c[0] + R * math.cos(ph), 3), round(c[1] + R * math.sin(ph), 3)])
    return pts


def main():
    OUT.mkdir(exist_ok=True)
    sp = {"what": "power-validation slope paths (uphill; C4 also downhill for the braked closure check)",
          "source": "results/20261003_power_model/validation/slope_sites/slope_candidates.json", "paths": {}}
    for k, v in SLOPES.items():
        sp["paths"][f"up_{k}"] = {"waypoints_ned": line(v["start"], v["end"]), "site": k, "slope_deg": v["slope_deg"]}
    sp["paths"]["down_C4"] = {"waypoints_ned": line(SLOPES["C4"]["end"], SLOPES["C4"]["start"]), "site": "C4"}
    (OUT / "slope_paths.json").write_text(json.dumps(sp, indent=1))
    fl = {"what": "bare Track D ground, before the track is built", "paths": {}}
    for lane in (-286.0, -290.0):
        fl["paths"][f"east_N{-lane:g}"] = {"waypoints_ned": line((lane, 65.0), (lane, 96.0))}
        fl["paths"][f"west_N{-lane:g}"] = {"waypoints_ned": line((lane, 96.0), (lane, 65.0))}
    (OUT / "flat_D0.json").write_text(json.dumps(fl, indent=1))
    tu = {"what": "constant-radius circles on bare Track D ground, centre N -290 E 80.5, start at the south point",
          "paths": {}}
    for R in (3.0, 6.0):
        for cw in (True, False):
            tu["paths"][f"R{R:g}_{'cw' if cw else 'ccw'}"] = {"waypoints_ned": circle(D0_CENTRE, R, cw=cw), "radius_m": R}
    (OUT / "turns_D0.json").write_text(json.dumps(tu, indent=1))
    bl = OUT / "bare_layout"; bl.mkdir(exist_ok=True)
    (bl / "layout.json").write_text(json.dumps({
        "frame": "AirSim NED of the current session (origin = PlayerStart on RA01; Husky spawn = (0,0))",
        "map": "/Game/RuralAustralia/Maps/RuralAustralia_Example_01", "seed": None, "order": [], "strips": [],
        "note": "EMPTY layout: bare-ground power-validation drives (no spawned props)"}, indent=1))
    print(f"plans -> {OUT}")


if __name__ == "__main__":
    main()
