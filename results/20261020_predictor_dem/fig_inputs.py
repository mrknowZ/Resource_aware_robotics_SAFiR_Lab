#!/usr/bin/env python3
"""Figure: UAV image patch next to its height-map patch for one segment per lane (SIMULATION, 2026-10-20).
Run: .venv-terrain/bin/python results/20261020_predictor_dem/fig_inputs.py  ->  fig_image_plus_heightmap.png (this folder)
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

OUT = Path(__file__).resolve().parent
REPO = OUT.parents[1]
f = np.load(OUT / "dem_features.npz")
ids = list(f["seg_id"])
pick = [next(i for i, s in enumerate(ids) if s.startswith(f"ls_L{k}_v070") and s.endswith("_k04")) for k in range(1, 9)]
fig, ax = plt.subplots(2, 8, figsize=(16, 4.6))
for c, i in enumerate(pick):
    ax[0, c].imshow(Image.open(REPO / f"results/20261015_predictor/patches/{ids[i]}.png"))
    im = ax[1, c].imshow(f["patches"][i], cmap="terrain", vmin=-0.6, vmax=0.6)
    g, x, r, _ = f["dem4"][i]
    ax[0, c].set_title(ids[i].split("_")[1], fontsize=10)
    ax[1, c].set_xlabel(f"grade {g:+.1f}°\ncross {x:.1f}°, rough {r*100:.1f} cm", fontsize=8)
    for a in ax[:, c]:
        a.set_xticks([]); a.set_yticks([])
ax[0, 0].set_ylabel("UAV image\n(4 m, travel up)"); ax[1, 0].set_ylabel("height map\n(m, rel. to mean)")
fig.colorbar(im, ax=ax[1, :], fraction=0.01, pad=0.01)
fig.suptitle("Predictor input per 2.5 m segment: survey image + height map (SIMULATION, Lake_Showcase)")
fig.savefig(OUT / "fig_image_plus_heightmap.png", dpi=110, bbox_inches="tight")
