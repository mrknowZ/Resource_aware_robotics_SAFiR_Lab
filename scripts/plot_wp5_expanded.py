#!/usr/bin/env python3
"""Publication figures for the expanded (167-sample, 3-seed) WP5 comparison.

Three panels, because the headline needs all three to be honest:
  fig_error_comparison  -- RMSE/MAE with seed error bars against the constant
  fig_pred_vs_actual    -- the prediction collapse that makes the RMSE win hollow
  fig_spread_and_rank   -- prediction spread and rank correlation, the two
                           diagnostics that contradict the RMSE result

Emits 300 DPI PNG (drafts/slides) and PDF (vector, camera-ready) into
results/20260921_wp5_expanded_dataset/figures/.

Colours are the three categorical slots carried over from the previous
comparison: orange / blue / aqua, validated for both light and dark surfaces and
for colour-vision separation. Greys carry the constant predictor so it never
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
SEEDS = (0, 1, 2)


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


def save(fig, out, name, dpi):
    for ext in ("png", "pdf"):
        fig.savefig(out / f"{name}.{ext}", dpi=dpi, bbox_inches="tight")
    plt.close(fig)


def fig_bars(cmp_, out, dpi):
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 3.0))
    for ax, key, title in zip(axes, ("rmse", "mae"), ("RMSE", "MAE")):
        means = [cmp_["models"][k][f"{key}_mean"] for k, _, _ in SERIES]
        sds = [cmp_["models"][k][f"{key}_sd"] for k, _, _ in SERIES]
        cols = [c for _, _, c in SERIES]
        xs = np.arange(len(SERIES))
        ax.bar(xs, means, width=0.62, color=cols, zorder=3,
               yerr=sds, capsize=4, error_kw={"ecolor": C_INK, "lw": 1.2})
        base = cmp_["constant"][key]
        ax.axhline(base, color=C_CONST, ls="--", lw=1.5, zorder=4,
                   label=f"constant predictor ({base:.3f})")
        ax.legend(loc="upper right", fontsize=8, handlelength=2.2,
                  borderpad=0.2, labelspacing=0.2)
        for x, v, s in zip(xs, means, sds):
            ax.annotate(f"{v:.3f}", xy=(x, v + s), xytext=(0, 4),
                        textcoords="offset points", ha="center",
                        fontsize=8.5, color=C_INK)
        ax.set_xticks(xs)
        ax.set_xticklabels([lbl.split(" (")[0] for _, lbl, _ in SERIES])
        ax.set_title(title, loc="left")
        ax.set_ylabel(r"error ($M_z$ units)" if key == "rmse" else "")
        ax.set_ylim(0, max(max(np.add(means, sds)), base) * 1.32)
        ax.yaxis.grid(True, color=C_GRID, lw=0.7, zorder=0)
        ax.set_axisbelow(True)
        for s_ in ("top", "right"):
            ax.spines[s_].set_visible(False)
    fig.suptitle("Aerial terrain roughness — lower is better "
                 "(held-out test, n=40, 3 seeds, bars = SD)",
                 x=0.005, ha="left", fontsize=10, fontweight="bold")
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    save(fig, out, "fig_error_comparison", dpi)


def fig_scatter(root, out, dpi):
    fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.8), sharex=True, sharey=True)
    P0 = json.loads((root / "dinov2_s0_eval" / "predictions.json").read_text())
    tgt = np.array([p["target"] for p in P0])
    hi = tgt.max() * 1.08
    for ax, (key, label, col) in zip(axes, SERIES):
        preds = np.array([[p[key] for p in
                           json.loads((root / f"{key}_s{s}_eval" /
                                       "predictions.json").read_text())]
                          for s in SEEDS])
        mean = preds.mean(axis=0)
        ax.plot([0, hi], [0, hi], ls="--", lw=1.2, color=C_MUTED, zorder=2)
        ax.scatter(tgt, mean, s=26, color=col, alpha=0.85, zorder=3,
                   edgecolor="white", linewidth=0.6)
        # Average the per-seed spread ratios rather than measuring the spread of
        # the seed-averaged predictions: averaging across seeds shrinks spread,
        # which would disagree with comparison.json and fig_spread_and_rank.
        ratio = float(np.mean([p.std() / tgt.std() for p in preds]))
        ax.set_title(f"{label}\nspread {ratio:.2f}× target", loc="left", fontsize=9)
        ax.set_xlim(0, hi)
        ax.set_ylim(0, hi)
        ax.set_aspect("equal", adjustable="box")
        ax.grid(True, color=C_GRID, lw=0.6, zorder=0)
        ax.set_axisbelow(True)
        for s_ in ("top", "right"):
            ax.spines[s_].set_visible(False)
        ax.set_xlabel(r"actual $M_z$")
    axes[0].set_ylabel(r"predicted $M_z$")
    axes[0].plot([], [], ls="--", lw=1.2, color=C_MUTED, label="perfect prediction")
    axes[0].legend(loc="upper left", fontsize=7.5, handlelength=2.0, borderpad=0.2)
    fig.suptitle("Predictions collapse to a near-constant band — "
                 "the RMSE margin is calibration, not terrain awareness",
                 x=0.005, ha="left", fontsize=10, fontweight="bold")
    fig.tight_layout(rect=(0, 0, 1, 0.90))
    save(fig, out, "fig_pred_vs_actual", dpi)


def fig_diagnostics(cmp_, out, dpi):
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.9))
    xs = np.arange(len(SERIES))
    cols = [c for _, _, c in SERIES]
    names = [lbl.split(" (")[0] for _, lbl, _ in SERIES]

    ax = axes[0]
    vals = [cmp_["models"][k]["pred_std_over_target_std"] for k, _, _ in SERIES]
    ax.bar(xs, vals, width=0.62, color=cols, zorder=3)
    ax.axhline(1.0, color=C_CONST, ls="--", lw=1.5, zorder=4,
               label="matches target spread")
    for x, v in zip(xs, vals):
        ax.annotate(f"{v:.2f}", xy=(x, v), xytext=(0, 3), textcoords="offset points",
                    ha="center", fontsize=8.5, color=C_INK)
    ax.set_ylim(0, 1.15)
    ax.set_title("Prediction spread ÷ target spread", loc="left")
    ax.legend(loc="upper right", fontsize=8, handlelength=2.2, borderpad=0.2)

    ax2 = axes[1]
    means = [cmp_["models"][k]["spearman_mean"] for k, _, _ in SERIES]
    sds = [cmp_["models"][k]["spearman_sd"] for k, _, _ in SERIES]
    ax2.bar(xs, means, width=0.62, color=cols, zorder=3, yerr=sds, capsize=4,
            error_kw={"ecolor": C_INK, "lw": 1.2})
    ax2.axhline(0.0, color=C_CONST, ls="-", lw=1.2, zorder=4)
    for x, v, s in zip(xs, means, sds):
        off = 4 if v >= 0 else -12
        ax2.annotate(f"{v:+.2f}", xy=(x, v + (s if v >= 0 else -s)), xytext=(0, off),
                     textcoords="offset points", ha="center", fontsize=8.5, color=C_INK)
    ax2.set_ylim(-0.35, 0.45)
    ax2.set_title(r"Rank correlation with true $M_z$ (Spearman $\rho$)", loc="left")

    for ax_ in (ax, ax2):
        ax_.set_xticks(xs)
        ax_.set_xticklabels(names)
        ax_.yaxis.grid(True, color=C_GRID, lw=0.7, zorder=0)
        ax_.set_axisbelow(True)
        for s_ in ("top", "right"):
            ax_.spines[s_].set_visible(False)
    fig.suptitle("Two diagnostics that contradict the RMSE result",
                 x=0.005, ha="left", fontsize=10, fontweight="bold")
    fig.tight_layout(rect=(0, 0, 1, 0.91))
    save(fig, out, "fig_spread_and_rank", dpi)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default="results/20260921_wp5_expanded_dataset")
    ap.add_argument("--dpi", type=int, default=300)
    a = ap.parse_args()
    root = Path(a.results)
    out = root / "figures"
    out.mkdir(parents=True, exist_ok=True)
    cmp_ = json.loads((root / "comparison.json").read_text())

    style()
    fig_bars(cmp_, out, a.dpi)
    fig_scatter(root, out, a.dpi)
    fig_diagnostics(cmp_, out, a.dpi)
    for f in sorted(out.iterdir()):
        print(f"  {f.name}  {f.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
