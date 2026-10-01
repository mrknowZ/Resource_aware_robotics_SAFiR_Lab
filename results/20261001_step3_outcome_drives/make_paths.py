"""Curved southbound (uphill) paths for Step 3 of the trajectory-outcome plan. Writes paths.json in the format
tt_capture_run.py --waypoints reads: {"paths": {name: {"waypoints_ned": [[N, E], ...]}}} (Husky NED frame = track frame).
S-curves from N 44.5 to N 13.5 around lane E 8: E = 8 + A sin(2 pi (44.5 - N) / L), 0.5 m spacing; peak curvature
A (2 pi / L)^2. They stay inside the track box (E 2-14). Run: python3 make_paths.py (from this folder or the repo root).
"""
import json, math
from pathlib import Path
paths = {}
for name, amp, lam in (("s_a15_l16", 1.5, 16.0), ("s_a25_l20", 2.5, 20.0)):
    pts = []
    n = 44.5
    while n >= 13.5 - 1e-9:
        pts.append([round(n, 3), round(8.0 + amp * math.sin(2 * math.pi * (44.5 - n) / lam), 3)])
        n -= 0.5
    paths[name] = {"waypoints_ned": pts, "amplitude_m": amp, "wavelength_m": lam,
                   "peak_curvature_1_m": round(amp * (2 * math.pi / lam) ** 2, 3)}
out = Path(__file__).resolve().parent / "paths.json"
out.write_text(json.dumps({"note": "Step 3 S-curves, southbound (uphill on the RA01 test track)", "paths": paths}, indent=1))
print({k: (len(v["waypoints_ned"]), v["peak_curvature_1_m"]) for k, v in paths.items()})
