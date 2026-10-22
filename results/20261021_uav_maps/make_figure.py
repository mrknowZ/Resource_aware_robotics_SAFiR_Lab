#!/usr/bin/env python3
"""The maps the explorer derives from the UAV view, side by side on survey photo C (SIMULATION, Lake_Showcase, 2026-10-21).
Photo -> surface (segmentation) map [colour rules + depth trees] -> height map [depth] -> slope -> risk gate (drivable / blocked).
Sources: experiments/20261014_lake_survey/C, results/20261015_explorer/world.npz, ml/exploration/world.py (World.traversable).
Run: .venv-terrain/bin/python results/20261021_uav_maps/make_figure.py -> uav_maps.png (this folder)
"""
import json
import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
from PIL import Image

OUT = Path(__file__).resolve().parent
REPO = OUT.parents[1]
sys.path.insert(0, str(REPO))
from ml.exploration.world import World  # noqa: E402

w = World.load(REPO / "results/20261015_explorer/world.npz")
m = json.loads((REPO / "experiments/20261014_lake_survey/C/top_meta.json").read_text())
W = m["scene_wh"][0]; half = W * 2 * m["alt_above_husky"] * math.tan(math.radians(30)) / W / 2
n0, e0 = m["drone_global"][0], m["drone_global"][1]
i = (w.north >= n0 - half) & (w.north <= n0 + half); j = (w.east >= e0 - half) & (w.east <= e0 + half)
sub = lambda a: a[np.ix_(i, j)]
ext = [w.east[j][0], w.east[j][-1], w.north[i][0], w.north[i][-1]]
INK2 = "#52514e"
plt.rcParams.update({"font.size": 12, "axes.titleweight": "bold", "axes.titlesize": 13, "figure.facecolor": "#fcfcfb"})
fig, axs = plt.subplots(1, 5, figsize=(22, 6.2))

img = np.clip(np.asarray(Image.open(REPO / "experiments/20261014_lake_survey/C/top_scene.png").convert("RGB"), float) * 1.8 / 255, 0, 1)
axs[0].imshow(img, extent=[e0 - half, e0 + half, n0 - half, n0 + half])
axs[0].set_title("1  UAV photo (input 1)\ncolour only, 80 m altitude", loc="left")

cls = sub(w.cls).astype(float); cls[cls == 255] = np.nan
cmap = ListedColormap(["#2a78d6", "#e9c46a", "#7fb069", "#6b4226"])
axs[1].imshow(cls, extent=ext, origin="lower", cmap=cmap, vmin=-0.5, vmax=3.5, interpolation="nearest")
axs[1].legend(handles=[Patch(color=c, label=l) for c, l in zip(cmap.colors, ["water", "sand", "grass", "trees"])],
              loc="lower left", fontsize=10, framealpha=0.9)
axs[1].set_title("2  Surface map (segmentation)\nclass per 0.25 m cell", loc="left")

z = sub(w.elev)
im = axs[2].imshow(z, extent=ext, origin="lower", cmap="terrain", vmin=-3.5, vmax=2.5)
fig.colorbar(im, ax=axs[2], fraction=0.046, label="m")
axs[2].set_title("3  Height map\nground height, trees removed", loc="left")

im = axs[3].imshow(sub(w.slope), extent=ext, origin="lower", cmap="YlOrRd", vmin=0, vmax=20)
fig.colorbar(im, ax=axs[3], fraction=0.046, label="degrees")
axs[3].set_title("4  Slope map\nfrom the height map (2 m)", loc="left")

t = sub(w.traversable).astype(float); t[sub(w.cls) == 255] = np.nan
axs[4].imshow(t, extent=ext, origin="lower", cmap=ListedColormap(["#e34948", "#1baf7a"]), vmin=0, vmax=1, interpolation="nearest")
axs[4].legend(handles=[Patch(color="#1baf7a", label="drivable"), Patch(color="#e34948", label="blocked")], loc="lower left",
              fontsize=10, framealpha=0.9)
axs[4].set_title(f"5  Risk gate (binary)\nslope ≤{w.max_slope_deg:g}°, away from water/trees", loc="left")
for a in axs:
    a.set_xlabel("east (m)", color=INK2)
axs[0].set_ylabel("north (m)", color=INK2)
notes = ["what the drone sees", "from photo COLOURS (rules) +\ntrees from the DEPTH image\n→ energy & vibration per surface",
         "from the DEPTH image\n→ slope, grade, energy", "→ risk gate (tip-over proxy)", "→ where paths may go"]
for a, n in zip(axs, notes):
    a.text(0.5, -0.30, n, transform=a.transAxes, ha="center", va="top", fontsize=11, color=INK2)
fig.suptitle("Maps the explorer makes from the UAV view (survey photo C, SIMULATION Lake_Showcase)", x=0.01, ha="left",
             fontsize=16, weight="bold")
fig.tight_layout(rect=(0, 0.05, 1, 0.94))
fig.savefig(OUT / "uav_maps.png", dpi=100)
print("saved", OUT / "uav_maps.png")
