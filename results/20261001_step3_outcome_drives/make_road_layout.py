"""Road 'layout' for the RA01 road drives of Step 3: two rectangles along the road (heading -48.2 deg from the start
N -0.88, E -0.64), road_se 0-8 m and road_nw 8-24 m, half-width 3 m, in the same format as the test-track layout.json
(strips with polygon_ne_m and surface), so scripts/trajectory_outcomes.py labels road windows. Writes road_layout.json."""
import json, math
from pathlib import Path
h = math.radians(-48.2); u = (math.cos(h), math.sin(h)); v = (-math.sin(h), math.cos(h)); s0 = (-0.88, -0.64)
def rect(a, b, w=3.0):
    return [[round(s0[0] + u[0] * t + v[0] * c, 3), round(s0[1] + u[1] * t + v[1] * c, 3)] for t, c in ((a, -w), (b, -w), (b, w), (a, w))]
lay = {"frame": "AirSim NED, Husky spawn frame", "map": "RuralAustralia_Example_01", "seed": "road",
       "note": "RA01 road, Step 3 (2026-10-01); rectangles are not axis-aligned, see the containment note",
       "strips": [{"name": "road_se", "surface": "road_se", "polygon_ne_m": rect(-2, 8)},
                  {"name": "road_nw", "surface": "road_nw", "polygon_ne_m": rect(8, 26)}]}
Path(__file__).resolve().parent.joinpath("road_layout.json").write_text(json.dumps(lay, indent=1))
print("ok")
