#!/usr/bin/env python3
"""Coverage within 10 m vs cell size and buffer length (moving Husky), same replay as compare.py. -> buffer.json"""
import json, runpy, numpy as np
from pathlib import Path
OUT = Path(__file__).resolve().parent
m = runpy.run_path(str(OUT / "compare.py"), run_name="lib")
P, est, ws, files, mid = m["Parameters"], m["estimate"], m["world_scan"], m["files"], m["mid"]
res = {}
for nsc in (20, 60):
    sc = [ws(f) for f in files[mid - nsc:mid]]; pts = np.vstack([s[0] for s in sc]); c = sc[-1][1]
    for name, p in [("0.4", P()), ("0.25", P(resolution=.25, fit_radius_cells=3, min_neighbors=10)),
                    ("0.2", P(resolution=.2, fit_radius_cells=4, min_neighbors=12))]:
        g = est(pts, c, p); n = g["cost"].shape[0]; ii, jj = np.meshgrid(np.arange(n), np.arange(n), indexing="ij")
        xy = g["origin"] + (np.stack([jj, ii], -1) + .5) * p.resolution; near = np.hypot(*(xy - c).transpose(2, 0, 1)) <= 10
        seen = (g["cost"] >= 0) & np.isfinite(g["elevation"])
        res[f"{nsc} scans ({nsc // 10} s), {name} m"] = round(float(seen[near].mean()), 3)
(OUT / "buffer.json").write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))
