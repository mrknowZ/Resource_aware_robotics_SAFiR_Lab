#!/usr/bin/env python3
"""Figure of the explorer's height map (SIMULATION, Lake_Showcase, 2026-10-21).
Source: results/20261015_explorer/world.npz (elev from the 80 m UAV survey depth image, trees removed; 0.25 m cells).
Panels: survey photo colours, height (colour + hillshade + lanes), slope, and a 3-D view (height x3).
Run: .venv-terrain/bin/python results/20261021_heightmap_view/make_figure.py -> heightmap.png (this folder)
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LightSource

OUT = Path(__file__).resolve().parent
REPO = OUT.parents[1]
w = np.load(REPO / "results/20261015_explorer/world.npz")
N, E, z, sl, cls = w["north"], w["east"], w["elev"], w["slope"], w["cls"]
lanes = json.loads((REPO / "results/20261014_sim_readings/lake/lanes.json").read_text())["lanes"]
ext = [E[0], E[-1], N[0], N[-1]]
land = np.isfinite(z)
zf = np.where(land, z, np.nanmin(z))

fig = plt.figure(figsize=(16, 13))
# 1 photo colours (same sampling as scripts/predictor_input_rviz.py survey_rgb)
def survey_rgb(north, east, gain=1.8):
    import math
    from PIL import Image
    NN, EE = np.meshgrid(north, east, indexing="ij")
    rgb = np.full(NN.shape + (3,), np.nan); best = np.full(NN.shape, np.inf)
    for p in "CEW":
        m = json.loads((REPO / f"experiments/20261014_lake_survey/{p}/top_meta.json").read_text())
        img = np.asarray(Image.open(REPO / f"experiments/20261014_lake_survey/{p}/top_scene.png").convert("RGB"), float) / 255
        W = m["scene_wh"][0]; mpp = 2 * m["alt_above_husky"] * math.tan(math.radians(30)) / W
        c = W / 2 + (EE - m["drone_global"][1]) / mpp; r = W / 2 - (NN - m["drone_global"][0]) / mpp
        ins = (c >= 0) & (c < W) & (r >= 0) & (r < W); d = np.hypot(c - W / 2, r - W / 2); t = ins & (d < best)
        rgb[t] = img[r[t].astype(int), c[t].astype(int)]; best[t] = d[t]
    return np.clip(np.nan_to_num(rgb, nan=0.15) * gain, 0, 1)

ax = fig.add_subplot(3, 1, 1)
ax.imshow(survey_rgb(N[::2], E[::2]), extent=ext, origin="lower")
ax.set_title("1  UAV survey photo (input 1, colour only)"); ax.set_ylabel("north (m)")

ax = fig.add_subplot(3, 1, 2)
ls = LightSource(azdeg=315, altdeg=35)
rgb = ls.shade(zf, cmap=plt.get_cmap("terrain"), vert_exag=4, blend_mode="soft", vmin=-3.5, vmax=2.5)
rgb[~land] = (0.85, 0.85, 0.85, 1)
ax.imshow(rgb, extent=ext, origin="lower")
cs = ax.contour(E, N, np.where(land, z, np.nan), levels=np.arange(-5, 3, 0.5), colors="k", linewidths=0.3, alpha=0.5)
for l in lanes:
    ax.plot([l["start"][1], l["end"][1]], [l["start"][0], l["end"][0]], "-", color="magenta", lw=2)
    ax.text(l["start"][1], l["start"][0] + 2, l["lane"], color="magenta", fontsize=9, weight="bold")
sm = plt.cm.ScalarMappable(cmap="terrain", norm=plt.Normalize(-3.5, 2.5))
fig.colorbar(sm, ax=ax, fraction=0.02, label="ground height (m)")
ax.set_title("2  HEIGHT MAP from the UAV depth image (trees removed, 0.25 m cells; contours every 0.5 m; magenta = driven lanes; grey = not surveyed)")
ax.set_ylabel("north (m)")

ax = fig.add_subplot(3, 2, 5)
im = ax.imshow(np.where(land, sl, np.nan), extent=ext, origin="lower", cmap="YlOrRd", vmin=0, vmax=20)
fig.colorbar(im, ax=ax, fraction=0.03, label="slope (deg, 2 m)"); ax.set_title("3  slope from the height map (risk gate 15°)")
ax.set_xlabel("east (m)")

ax = fig.add_subplot(3, 2, 6, projection="3d")
s = 6
EE, NN = np.meshgrid(E[::s], N[::s])
Z = np.where(land[::s, ::s], z[::s, ::s], np.nan)
ax.plot_surface(EE, NN, Z * 3, facecolors=plt.cm.terrain((np.nan_to_num(Z, nan=-3.5) + 3.5) / 6), linewidth=0, antialiased=False, rstride=1, cstride=1, shade=False)
ax.set_box_aspect((np.ptp(E), np.ptp(N), 35)); ax.view_init(elev=35, azim=-110)
ax.set_title("4  3-D view (height ×3)"); ax.set_xlabel("east"); ax.set_ylabel("north"); ax.set_zticks([])
v = z[land]
fig.suptitle(f"Explorer height map, SIMULATION Lake_Showcase: {land.sum() * 0.0625:.0f} m² surveyed, height {np.percentile(v, 1):.1f} to "
             f"{np.percentile(v, 99):.1f} m (1–99 %), median slope on land {np.nanmedian(sl[(cls == 1) | (cls == 2)]):.1f}°", fontsize=13)
fig.tight_layout()
fig.savefig(OUT / "heightmap.png", dpi=95)
print("saved", OUT / "heightmap.png")
