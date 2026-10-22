#!/usr/bin/env python3
"""Presentation figures: how the predictor f is trained — the data, the splits and the results (SIMULATION, 2026-10-21).

Reads only existing files (nothing is re-fitted):
  results/20261014_sim_readings/lake/readings_segments.csv   measured labels + inputs per 2.5 m segment
  results/20261014_sim_readings/lake/lanes.json, results/20261015_explorer/world.npz   lanes, height map
  results/20261015_predictor/patches/, results/20261020_predictor_dem/dem_features.npz   input examples
  results/20261020_predictor_dem/scores.json, predictions.csv   held-out results (protocol: PROTOCOL.md there)
Writes (this folder): fig1_pipeline.png ... fig7_energy_pred_vs_meas.png
Run: .venv-terrain/bin/python results/20261021_training_explained/make_figures.py
"""
import csv
import json
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyBboxPatch
from PIL import Image

OUT = Path(__file__).resolve().parent
REPO = OUT.parents[1]
LAKE = REPO / "results/20261014_sim_readings/lake"
DEM = REPO / "results/20261020_predictor_dem"
# reference palette (dataviz skill), validated all-pairs for 3 slots; grey = baseline
BLUE, ORANGE, AQUA, GREY, LGREY = "#2a78d6", "#eb6834", "#1baf7a", "#8a8984", "#d9d8d4"
INK, INK2, SURF = "#0b0b0b", "#52514e", "#fcfcfb"
plt.rcParams.update({"font.size": 13, "axes.edgecolor": LGREY, "axes.labelcolor": INK2, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
                     "figure.facecolor": SURF, "axes.facecolor": SURF, "savefig.facecolor": SURF,
                     "axes.titleweight": "bold", "axes.titlesize": 14, "axes.grid": False})
FOOT = "SIMULATION (HERCULES, Lake_Showcase, simulated Husky) · not a Jackal result"

segs = list(csv.DictReader((LAKE / "readings_segments.csv").open()))
rows = [s for s in segs if s["phase"] == "cruise" and not s["capture_gate_failures"]]
LANES = [f"L{i}" for i in range(1, 9)]
SPEEDS = ["0.5", "0.7", "0.85"]


def foot(fig):
    fig.text(0.01, 0.01, FOOT, fontsize=10, color=INK2)


# ---------------------------------------------------------------- 1 pipeline
def fig1():
    fig, ax = plt.subplots(figsize=(17, 7)); ax.axis("off"); ax.set_xlim(0, 17); ax.set_ylim(0, 7)
    def box(x, y, w, h, title, body, col):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.15", fc="white", ec=col, lw=2))
        ax.text(x + 0.15, y + h - 0.25, title, fontsize=13, weight="bold", color=INK, va="top")
        ax.text(x + 0.15, y + h - 0.7, body, fontsize=11, color=INK2, va="top", linespacing=1.4)
    def arrow(x0, y0, x1, y1):
        ax.annotate("", (x1, y1), (x0, y0), arrowprops=dict(arrowstyle="-|>", color=GREY, lw=1.8))
    box(0.2, 4.0, 3.3, 2.6, "1  Drone survey", "80 m altitude, before driving\ncolour photo + depth image\n→ surface map, height map\n(input 1: UAV aerial view)", BLUE)
    box(0.2, 0.6, 3.3, 2.6, "2  Plan the drives", "8 straight lanes L1–L8\n3 speeds: 0.5 / 0.7 / 0.85 m/s\n2 repeats → 48 drives\n(input 4: x, ẋ)", BLUE)
    box(4.3, 2.2, 3.7, 2.8, "3  Drive and record", "simulated Husky follows the lane\n(pure pursuit + speed control)\nIMU, LiDAR, poses, clock\nbattery model on the real motion", GREY)
    box(8.8, 2.2, 3.7, 2.8, "4  Cut into 2.5 m segments", "515 segments from 48 drives\nkeep: cruise only (no start /\nbraking), capture gates passed\n→ 362 training rows, 45 drives", GREY)
    box(13.2, 4.0, 3.7, 2.6, "5a  Measured labels", "1 time   2 energy + SoC\n3 new area (LiDAR)\n4 IMU vibration Mz, Δv\n5 d_min (LiDAR), gyro, tilt", ORANGE)
    box(13.2, 0.6, 3.7, 2.6, "5b  Inputs per segment", "4 m drone patch → image features\n4 m height-map patch: grade,\ncross slope, roughness, relief\nreference speed v_ref", AQUA)
    arrow(3.5, 5.3, 4.3, 4.2); arrow(3.5, 1.9, 4.3, 3.0); arrow(8.0, 3.6, 8.8, 3.6)
    arrow(12.5, 4.0, 13.2, 5.0); arrow(12.5, 3.2, 13.2, 2.2)
    ax.text(8.5, 0.25, "6  Train a model per output: inputs (5b) → label (5a); test on lanes the model never saw (leave-one-lane-out)",
            ha="center", fontsize=13, weight="bold", color=INK)
    ax.set_title("How the training data is made", loc="left", fontsize=18)
    foot(fig); fig.savefig(OUT / "fig1_pipeline.png", dpi=110, bbox_inches="tight"); plt.close(fig)


# ---------------------------------------------------------------- 2 dataset
def fig2():
    fig = plt.figure(figsize=(16, 9))
    # a) lanes on the height map
    ax = fig.add_axes([0.04, 0.52, 0.92, 0.40])
    w = np.load(REPO / "results/20261015_explorer/world.npz")
    z = w["elev"]; N, E = w["north"], w["east"]
    im = ax.imshow(np.where(np.isfinite(z), z, np.nan), extent=[E[0], E[-1], N[0], N[-1]], origin="lower", cmap="terrain",
                   vmin=-3.5, vmax=2.5)
    for l in json.loads((LAKE / "lanes.json").read_text())["lanes"]:
        ax.plot([l["start"][1], l["end"][1]], [l["start"][0], l["end"][0]], color=INK, lw=3)
        ax.text(l["start"][1] - 3, l["start"][0] + 3, l["lane"], fontsize=12, weight="bold", color=INK)
    fig.colorbar(im, ax=ax, fraction=0.015, label="ground height (m)")
    ax.set_title("a  Where the robot drove: 8 lanes on the height map (black lines)", loc="left"); ax.set_xlabel("east (m)")
    ax.set_ylabel("north (m)")
    # b) rows per lane, stacked by speed
    ax = fig.add_axes([0.05, 0.08, 0.40, 0.33])
    ct = Counter((r["lane"], r["in_v_ref"]) for r in rows)
    bottom = np.zeros(8)
    for sp, col in zip(SPEEDS, (BLUE, ORANGE, AQUA)):
        v = np.array([ct[(l, sp)] for l in LANES])
        ax.bar(LANES, v, bottom=bottom, color=col, edgecolor=SURF, linewidth=2, label=f"{sp} m/s", width=0.7)
        bottom += v
    for i, b in enumerate(bottom):
        ax.text(i, b + 1, f"{int(b)}", ha="center", fontsize=11, color=INK)
    ax.set_ylabel("training rows (2.5 m segments)"); ax.legend(frameon=False, ncol=3, loc="upper left", bbox_to_anchor=(0, 1.12))
    ax.set_title("b  Rows per lane and reference speed", loc="left", pad=28); ax.set_ylim(0, 62)
    ax.annotate("L1 at 0.5 m/s: both drives\nfailed the capture gates\n(uphill slip), excluded", (0, 18), (0.2, 54), fontsize=9,
                color=INK2, arrowprops=dict(arrowstyle="-", color=GREY, lw=0.8))
    # c) funnel
    ax = fig.add_axes([0.60, 0.08, 0.36, 0.33])
    n_all, n_cruise = len(segs), sum(s["phase"] == "cruise" for s in segs)
    steps = [("all segments", n_all), ("cruise only\n(no start/braking)", n_cruise), ("capture gates passed\n= training rows", len(rows))]
    for i, (lab, n) in enumerate(steps):
        ax.barh(2 - i, n, color=GREY if i < 2 else BLUE, height=0.6)
        ax.text(n + 8, 2 - i, f"{n}", va="center", fontsize=13, color=INK, weight="bold")
    ax.set_yticks([2, 1, 0], [s[0] for s in steps]); ax.set_xlim(0, 600); ax.set_xlabel("segments")
    sc = Counter(r["surface"] for r in rows)
    ax.set_title(f"c  From 48 drives to {len(rows)} rows  (grass {sc['grass']}, sand {sc['sand']}, boundary {sc['boundary']})",
                 loc="left")
    fig.suptitle("The training data", x=0.04, ha="left", fontsize=18, weight="bold")
    foot(fig); fig.savefig(OUT / "fig2_dataset.png", dpi=110); plt.close(fig)


# ---------------------------------------------------------------- 3 label distributions
OUTS = [("1 time", "out_T_s", "s"), ("2 energy (modelled)", "E_model_J", "J"), ("3 new area", "out_area_new_m2", "m²"),
        ("4 traversability: IMU vibration Mz", "out_Mz", ""), ("4 traversability: Δv", "out_dv", "m/s"),
        ("5 risk: closest obstacle d_min", "out_d_min_m", "m"), ("5 risk: gyro Mω", "out_Momega", "rad/s"),
        ("5 risk: max tilt", "out_tilt_max_deg", "°")]


def fig3():
    fig, axs = plt.subplots(2, 4, figsize=(16, 8))
    for ax, (t, c, u) in zip(axs.ravel(), OUTS):
        for sp, col in zip(SPEEDS, (BLUE, ORANGE, AQUA)):
            v = np.array([float(r[c]) for r in rows if r["in_v_ref"] == sp])
            ax.hist(v, bins=18, color=col, alpha=0.55, label=f"{sp} m/s", histtype="stepfilled", edgecolor=col, linewidth=1.5)
        allv = np.array([float(r[c]) for r in rows])
        ax.set_title(t, loc="left", fontsize=12); ax.set_xlabel(u); ax.set_yticks([])
        ax.text(0.98, 0.95, f"mean {allv.mean():.3g}\nsd {allv.std():.2g}", transform=ax.transAxes, ha="right", va="top",
                fontsize=10, color=INK2)
    axs[0, 0].legend(frameon=False, fontsize=10, loc="upper left", bbox_to_anchor=(0, 0.8))
    fig.suptitle(f"What the robot measured: the 5 outputs (labels), {len(rows)} segments, by reference speed",
                 x=0.01, ha="left", fontsize=17, weight="bold")
    fig.tight_layout(rect=(0, 0.03, 1, 0.95)); foot(fig)
    fig.savefig(OUT / "fig3_labels.png", dpi=110); plt.close(fig)


# ---------------------------------------------------------------- 4 inputs
def fig4():
    f = np.load(DEM / "dem_features.npz"); ids = list(f["seg_id"])
    pick = [next(i for i, s in enumerate(ids) if s.startswith(f"ls_L{k}_v070") and s.endswith("_k04")) for k in (1, 3, 7, 8)]
    meas = {f"{s['drive']}_k{int(s['k']):02d}": s for s in segs}
    fig, axs = plt.subplots(2, 4, figsize=(16, 8.2))
    for c, i in enumerate(pick):
        sid = ids[i]; m = meas[sid]
        img = np.clip(np.asarray(Image.open(REPO / f"results/20261015_predictor/patches/{sid}.png"), float) * 1.8 / 255, 0, 1)
        axs[0, c].imshow(img); hm = axs[1, c].imshow(f["patches"][i], cmap="terrain", vmin=-0.6, vmax=0.6)
        g, x, r_, _ = f["dem4"][i]
        axs[0, c].set_title(f"{m['lane']} · {m['surface']} · v_ref {m['in_v_ref']} m/s", fontsize=12)
        axs[1, c].set_xlabel(f"grade {g:+.1f}°, cross {x:.1f}°\nmeasured: energy {float(m['E_model_J']):.0f} J, Mz {float(m['out_Mz']):.3f}",
                             fontsize=11)
        for a in axs[:, c]:
            a.set_xticks([]); a.set_yticks([])
    axs[0, 0].set_ylabel("drone image patch\n4 m, travel up"); axs[1, 0].set_ylabel("height-map patch\n(m, relative)")
    fig.colorbar(hm, ax=axs[1, :], fraction=0.012, pad=0.01)
    fig.suptitle("What the model sees per segment: drone image + height map + reference speed",
                 x=0.01, ha="left", fontsize=17, weight="bold")
    foot(fig); fig.savefig(OUT / "fig4_inputs.png", dpi=110, bbox_inches="tight"); plt.close(fig)


# ---------------------------------------------------------------- 5 validation scheme
def fig5():
    fig, axs = plt.subplots(1, 2, figsize=(16, 6), gridspec_kw={"width_ratios": [8, 3.4]})
    ax = axs[0]
    for k in range(8):
        for j in range(8):
            ax.add_patch(plt.Rectangle((j, 7 - k), 0.92, 0.85, color=ORANGE if j == k else BLUE, alpha=1 if j == k else 0.35))
    ax.set_xlim(0, 8); ax.set_ylim(0, 8); ax.set_xticks(np.arange(8) + 0.46, LANES)
    ax.set_yticks(np.arange(8) + 0.43, [f"fold {8 - i}" for i in range(8)]); ax.tick_params(length=0)
    ax.set_title("a  Leave-one-lane-out: 8 folds", loc="left")
    ax.text(0, -0.9, "orange = test lane (never seen in training), blue = training lanes. Every lane is tested once.",
            fontsize=11, color=INK2)
    ax = axs[1]
    areas = [("east", "L1–L3"), ("west", "L4–L6"), ("beach", "L7–L8")]
    for k in range(3):
        for j in range(3):
            ax.add_patch(plt.Rectangle((j, 2 - k), 0.92, 0.85, color=ORANGE if j == k else BLUE, alpha=1 if j == k else 0.35))
    ax.set_xlim(0, 3); ax.set_ylim(0, 3); ax.set_xticks(np.arange(3) + 0.46, [f"{a}\n{l}" for a, l in areas])
    ax.set_yticks(np.arange(3) + 0.43, ["fold 3", "fold 2", "fold 1"]); ax.tick_params(length=0)
    ax.set_title("b  Leave-one-area-out: 3 folds", loc="left")
    for a in axs:
        a.spines[:].set_visible(False)
    fig.suptitle("How the models are tested (protocol written before fitting)", x=0.01, ha="left", fontsize=17, weight="bold")
    fig.text(0.01, 0.06, "Models: constant (training mean) · speed only (v_ref, v_ref²) · image + speed (DINOv2 / ResNet18, PCA16, ridge) · "
             "height map + speed (4 features, ridge). Uncertainty: 95 % bootstrap over whole drives (scores.json).", fontsize=11, color=INK2)
    fig.tight_layout(rect=(0, 0.08, 1, 0.93)); foot(fig)
    fig.savefig(OUT / "fig5_validation.png", dpi=110); plt.close(fig)


# ---------------------------------------------------------------- 6 results
def fig6():
    sc = json.loads((DEM / "scores.json").read_text())
    fig, axs = plt.subplots(1, 2, figsize=(16, 8), sharey=True)
    labels = [o[0] for o in OUTS]
    models = [("speed only", "speed", GREY), ("image + speed (better of DINOv2 / ResNet18, optimistic)", None, BLUE), ("height map + speed", "dem+speed", ORANGE)]
    for ax, split in zip(axs, ("lane_out", "area_out")):
        y = np.arange(len(OUTS))[::-1]
        for k, (lab, key, col) in enumerate(models):
            vals = []
            for _, c, _ in OUTS:
                R = sc[f"{split}/{c}"]["rmse"]
                r = min(R["dinov2+speed"], R["resnet18+speed"]) if key is None else R[key]
                vals.append(100 * (1 - r / R["const"]))
            ax.barh(y + (1 - k) * 0.26, vals, height=0.24, color=col, label=lab, edgecolor=SURF, linewidth=1)
            for yy, v in zip(y + (1 - k) * 0.26, vals):
                if abs(v) >= 3:
                    ax.text(v + (1 if v >= 0 else -1), yy, f"{v:+.0f}%", va="center", ha="left" if v >= 0 else "right",
                            fontsize=9, color=INK)
        ax.axvline(0, color=INK2, lw=1)
        ax.set_yticks(np.arange(len(OUTS))[::-1], labels); ax.set_xlim(-42, 72)
        ax.set_title("a  Lanes never seen in training" if split == "lane_out" else "b  Areas never seen in training", loc="left")
    h, l = axs[0].get_legend_handles_labels()
    fig.legend(h, l, frameon=False, loc="upper left", bbox_to_anchor=(0.01, 0.93), ncol=3, fontsize=12)
    fig.supxlabel("error reduction vs. a constant guess (%; higher is better; below 0 = worse than guessing the average)", y=0.11, fontsize=12, color=INK2)
    fig.suptitle("Results: how much each model beats a constant guess, per output", x=0.01, ha="left", fontsize=17, weight="bold")
    fig.text(0.01, 0.05, "Energy is MODELLED from slope and surface, so the height map predicting it is a consistency check. "
             "Area, d_min, gyro, tilt, Δv: no model clearly beats the constant (no signal from a 4 m patch).", fontsize=11, color=INK2)
    fig.tight_layout(rect=(0, 0.12, 1, 0.88)); foot(fig)
    fig.savefig(OUT / "fig6_results.png", dpi=110); plt.close(fig)


# ---------------------------------------------------------------- 7 predicted vs measured energy
def fig7():
    pr = [p for p in csv.DictReader((DEM / "predictions.csv").open()) if p["split"] == "lane_out" and p["target"] == "E_model_J"]
    y = np.array([float(p["y"]) for p in pr])
    fig, axs = plt.subplots(1, 3, figsize=(16, 5.8), sharex=True, sharey=True)
    for ax, (lab, key, col) in zip(axs, (("speed only", "speed", GREY), ("ResNet18 image + speed", "resnet18+speed", BLUE),
                                         ("height map + speed", "dem+speed", ORANGE))):
        p = np.array([float(q[key]) for q in pr])
        ax.scatter(y, p, s=22, color=col, alpha=0.7, edgecolor=SURF, linewidth=0.5)
        ax.plot([100, 850], [100, 850], color=INK2, lw=1, ls="--")
        rmse = np.sqrt(np.mean((p - y) ** 2)); r = np.corrcoef(p, y)[0, 1]
        ax.set_title(f"{lab}\nRMSE {rmse:.0f} J, r {r:.2f}", loc="left", fontsize=13)
        ax.set_xlabel("measured energy per segment (J, modelled)")
    axs[0].set_ylabel("predicted energy (J)")
    fig.suptitle("Energy per 2.5 m segment: predicted vs measured on lanes never seen in training (dashed = perfect)",
                 x=0.01, ha="left", fontsize=16, weight="bold")
    fig.tight_layout(rect=(0, 0.04, 1, 0.92)); foot(fig)
    fig.savefig(OUT / "fig7_energy_pred_vs_meas.png", dpi=110); plt.close(fig)


for f in (fig1, fig2, fig3, fig4, fig5, fig6, fig7):
    f(); print("done", f.__name__)
