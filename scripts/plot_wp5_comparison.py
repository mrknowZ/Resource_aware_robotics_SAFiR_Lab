#!/usr/bin/env python3
"""Publication figures for the WP5 three-way Mz comparison.

Emits 300 DPI PNG (for drafts/slides) and PDF (vector, for camera-ready) into
results/20260920_wp5_three_way_comparison/figures/.

Colours are the three categorical slots validated for both light and dark
surfaces (orange / blue / aqua). An earlier orange-blue-violet choice failed
colour-vision separation: violet vs blue measured deltaE 1.9 under protanopia,
i.e. indistinguishable. Greys carry the constant-predictor baseline so it never
competes with a model for identity.
"""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

C_RESNET, C_DINOV2, C_DINOV3 = "#eb6834", "#2a78d6", "#1baf7a"
C_CONST, C_INK, C_MUTED, C_GRID = "#52514e", "#0b0b0b", "#8a8985", "#dedede"

SERIES = [("resnet18", "ResNet18 (scratch)", C_RESNET),
          ("dinov2", "DINOv2 (frozen)", C_DINOV2),
          ("dinov3", "DINOv3 (frozen)", C_DINOV3)]


def style():
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 9,
        "axes.edgecolor": C_MUTED, "axes.labelcolor": C_INK,
        "axes.titlesize": 10, "axes.titleweight": "bold", "axes.labelsize": 9,
        "xtick.color": C_INK, "ytick.color": C_INK,
        "xtick.labelsize": 8.5, "ytick.labelsize": 8.5,
        "legend.frameon": False, "legend.fontsize": 8.5,
        "figure.facecolor": "white", "axes.facecolor": "white",
        "savefig.facecolor": "white", "axes.grid": False,
    })


def fig_bars(m, out, dpi):
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.9))
    for ax, key, title in zip(axes, ("rmse", "mae"), ("RMSE", "MAE")):
        vals = [m[k][key] for k, _, _ in SERIES]
        cols = [c for _, _, c in SERIES]
        xs = np.arange(len(SERIES))
        ax.bar(xs, vals, width=0.62, color=cols, zorder=3)
        base = m["constant"][key]
        ax.axhline(base, color=C_CONST, ls="--", lw=1.5, zorder=4,
                   label=f"constant predictor ({base:.3f})")
        ax.legend(loc="upper right", fontsize=8, handlelength=2.2,
                  borderpad=0.2, labelspacing=0.2)
        for x, v in zip(xs, vals):
            ax.annotate(f"{v:.3f}", xy=(x, v), xytext=(0, 3),
                        textcoords="offset points", ha="center",
                        fontsize=8.5, color=C_INK)
        ax.set_xticks(xs)
        ax.set_xticklabels([lbl.split(" (")[0] for _, lbl, _ in SERIES])
        ax.set_title(title, loc="left")
        ax.set_ylabel(r"error ($M_z$ units)" if key == "rmse" else "")
        ax.set_ylim(0, max(max(vals), base) * 1.30)
        ax.yaxis.grid(True, color=C_GRID, lw=0.7, zorder=0)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    fig.suptitle("Aerial terrain roughness prediction — lower is better "
                 "(held-out test, n=35)", x=0.005, ha="left",
                 fontsize=10, fontweight="bold")
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    for ext in ("png", "pdf"):
        fig.savefig(out / f"fig_error_comparison.{ext}", dpi=dpi,
                    bbox_inches="tight")
    plt.close(fig)


def fig_scatter(pts, out, dpi):
    fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.7), sharex=True, sharey=True)
    tgt = np.array([p["target"] for p in pts])
    hi = max(tgt.max(), max(max(p[k] for p in pts if p.get(k) is not None)
                            for k, _, _ in SERIES)) * 1.08
    for ax, (key, label, col) in zip(axes, SERIES):
        pred = np.array([p[key] for p in pts])
        ax.plot([0, hi], [0, hi], ls="--", lw=1.2, color=C_MUTED, zorder=2)
        ax.scatter(tgt, pred, s=26, color=col, alpha=0.85, zorder=3,
                   edgecolor="white", linewidth=0.6)
        rmse = float(np.sqrt(np.mean((pred - tgt) ** 2)))
        ax.set_title(f"{label}\nRMSE {rmse:.4f}", loc="left", fontsize=9)
        ax.set_xlim(0, hi); ax.set_ylim(0, hi)
        ax.set_aspect("equal", adjustable="box")
        ax.grid(True, color=C_GRID, lw=0.6, zorder=0)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.set_xlabel(r"actual $M_z$")
    axes[0].set_ylabel(r"predicted $M_z$")
    axes[0].plot([], [], ls="--", lw=1.2, color=C_MUTED, label="perfect prediction")
    axes[0].legend(loc="upper left", fontsize=7.5, handlelength=2.0,
                   borderpad=0.2)
    # Predictions collapse into a narrow band while targets span an order of
    # magnitude -- that flatness IS the result, so say it on the figure.
    axes[1].annotate("predictions collapse to a narrow band",
                     xy=(hi * 0.30, hi * 0.20), fontsize=7.5, color=C_MUTED)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(out / f"fig_pred_vs_actual.{ext}", dpi=dpi,
                    bbox_inches="tight")
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default="results/20260920_wp5_three_way_comparison")
    ap.add_argument("--dpi", type=int, default=300)
    a = ap.parse_args()
    root = Path(a.results)
    out = root / "figures"; out.mkdir(parents=True, exist_ok=True)

    metrics, rec = {}, {}
    for key, _, _ in SERIES:
        m = json.loads((root / f"{key}_Mz_eval" / "metrics.json").read_text())["overall"]
        name = [k for k in m if k != "constant"][0]
        metrics[key] = {"rmse": m[name]["rmse"], "mae": m[name]["mae"]}
        metrics["constant"] = {"rmse": m["constant"]["rmse"],
                               "mae": m["constant"]["mae"]}
        for r in json.loads((root / f"{key}_Mz_eval" / "predictions.json").read_text()):
            rec.setdefault(r["patch_id"], {"target": r["target"]})[key] = r[name]
    pts = [v for v in rec.values() if all(k in v for k, _, _ in SERIES)]

    style()
    fig_bars(metrics, out, a.dpi)
    fig_scatter(pts, out, a.dpi)
    print(f"{len(pts)} test points -> {out}")
    for f in sorted(out.iterdir()):
        print(f"  {f.name}  {f.stat().st_size//1024} KB")


if __name__ == "__main__":
    main()
