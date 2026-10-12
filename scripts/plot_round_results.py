#!/usr/bin/env python3
"""Figures for the Cesium test rounds: does any model beat guessing the average, and why not.

Run with the project venv (system matplotlib is broken against NumPy 2):
    .venv-terrain/bin/python scripts/plot_round_results.py results/20260924_figures

Reads: results/20260924_{cesium10_eval,round2_eval_by_run,round2_eval_by_area}/
bootstrap_summary.json (run scripts/bootstrap_eval.py first) and per-fold
predictions, plus results/20260924_round2_dataset/dataset/dataset.json.

Writes three PNGs:
  1_error_vs_constant.png  RMSE and MAE minus the constant, 95% cluster-bootstrap CI
  2_predicted_vs_actual.png  round 2, leave-one-run-out, seed-averaged predictions
  3_why_label_varies.png   Mz of every sample, grouped by run and surface
"""

if __package__:
    from .field.output_safety import guard_outputs, consume_overwrite_flag
else:
    try:
        from field.output_safety import guard_outputs, consume_overwrite_flag
    except ModuleNotFoundError:  # file-based test imports from the repository root
        from scripts.field.output_safety import guard_outputs, consume_overwrite_flag
import importlib.util
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

REPO = Path(__file__).resolve().parent.parent
INK, INK2, GRID, SURF, BLUE = "#0b0b0b", "#52514e", "#e6e6e1", "#fcfcfb", "#2a78d6"
MODELS = [("resnet18", "ResNet18 (ImageNet)"), ("dinov2", "DINOv2 (frozen)"),
          ("dinov3", "DINOv3 (frozen)"), ("colour ridge", "Colour only (ridge)")]
TESTS = [("20260924_cesium10_eval", "Round 1 · run held out\n57 samples, 10 runs"),
         ("20260924_round2_eval_by_run", "Round 2 · run held out\n120 samples, 9 runs"),
         ("20260924_round2_eval_by_area", "Round 2 · area held out\n120 samples, 4 areas")]

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": INK,
                     "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
                     "axes.edgecolor": GRID, "axes.facecolor": SURF, "figure.facecolor": SURF,
                     "savefig.facecolor": SURF, "axes.titleweight": "bold", "axes.titlesize": 10})


def style(ax):
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.grid(axis="x", color=GRID, linewidth=1)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)


def fig1(out):
    fig, axes = plt.subplots(2, 3, figsize=(13.5, 6.4))
    for c, (d, title) in enumerate(TESTS):
        s = json.loads((REPO / "results" / d / "bootstrap_summary.json").read_text())
        for r, (key, lab) in enumerate((("d_rmse", "RMSE"), ("d_mae", "MAE"))):
            ax = axes[r, c]; style(ax)
            ax.axvline(0, color=INK2, linewidth=1.2)
            for i, (m, name) in enumerate(MODELS):
                v = s["models"][m]; lo, hi = v[key + "_ci"]
                sig = lo > 0 or hi < 0
                ax.plot([lo, hi], [i, i], color=BLUE, linewidth=2, solid_capstyle="round")
                ax.plot(v[key], i, "o", markersize=8, markeredgewidth=2, color=BLUE,
                        markerfacecolor=BLUE if sig else SURF, markeredgecolor=BLUE, zorder=3)
            ax.set_yticks(range(len(MODELS)))
            ax.set_yticklabels([n for _, n in MODELS] if c == 0 else [""] * len(MODELS))
            ax.set_ylim(len(MODELS) - 0.5, -0.9)          # first model on top, same in every panel
            if r == 0:
                ax.set_title(title, loc="left", pad=10)
            ax.set_xlabel(f"{lab} minus guessing-the-average  (← better | worse →)", fontsize=9)
            ax.text(0, -0.72, " guess-the-average", color=INK2, fontsize=8, ha="left", va="center")
    fig.suptitle("No model beats guessing the average vibration", x=0.01, ha="left",
                 fontsize=14, fontweight="bold")
    fig.text(0.01, 0.925, "Dot = model's error minus the constant's; bar = 95% interval (bootstrap by run). "
             "Filled dot = interval excludes zero (a real difference). Every filled dot is on the worse side.",
             color=INK2, fontsize=9)
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    fig.savefig(out / "1_error_vs_constant.png", dpi=150); plt.close(fig)


def fig2(out):
    spec = importlib.util.spec_from_file_location("be", REPO / "scripts" / "bootstrap_eval.py")
    be = importlib.util.module_from_spec(spec); spec.loader.exec_module(be)
    rows = list(be.collect(REPO / "results" / "20260924_round2_eval_by_run").values())
    t = np.array([r["target"] for r in rows])
    panels = [("constant", "Guessing the average")] + MODELS
    fig, axes = plt.subplots(1, 5, figsize=(15, 3.6), sharex=True, sharey=True)
    lo, hi = 3e-5, 1.5
    for ax, (m, name) in zip(axes, panels):
        style(ax); ax.grid(axis="y", color=GRID, linewidth=1)
        p = np.array([r[m] for r in rows])
        ax.plot([lo, hi], [lo, hi], color=INK2, linewidth=1)
        ax.scatter(t, np.clip(p, lo, None), s=22, color=BLUE, alpha=0.75, edgecolors=SURF, linewidths=1)
        ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlim(lo, hi); ax.set_ylim(lo, hi)
        ax.set_title(name, loc="left"); ax.set_xlabel("actual vibration (Mz)", fontsize=9)
    axes[0].set_ylabel("predicted vibration (Mz)")
    fig.suptitle("Predictions sit in a flat band — they do not follow the actual vibration",
                 x=0.01, ha="left", fontsize=13, fontweight="bold")
    fig.text(0.01, 0.86, "Round 2, run held out, 120 samples. Grey line = perfect prediction. "
             "Points should lie along it; instead every model predicts roughly the same value for everything.",
             color=INK2, fontsize=9)
    fig.tight_layout(rect=(0, 0, 1, 0.84))
    fig.savefig(out / "2_predicted_vs_actual.png", dpi=150); plt.close(fig)


def fig3(out):
    d = json.loads((REPO / "results" / "20260924_round2_dataset" / "dataset" / "dataset.json").read_text())
    S = d["samples"]
    order = ["paved_lot", "grass_field", "paved_road", "gravel_yard", "grass_strip"]
    nice = {"paved_lot": "paved lot", "grass_field": "grass field", "paved_road": "paved road",
            "gravel_yard": "gravel yard", "grass_strip": "grass strip"}
    runs = []
    for t in order:
        for r in sorted({s["run_id"] for s in S if s["terrain"] == t}):
            runs.append((t, r))
    fig, ax = plt.subplots(figsize=(12, 4.6)); style(ax)
    ax.grid(axis="x", visible=False); ax.grid(axis="y", color=GRID, linewidth=1)
    rng = np.random.default_rng(0)
    for i, (t, r) in enumerate(runs):
        m = np.array([s["Mz"] for s in S if s["run_id"] == r])
        ax.scatter(i + rng.uniform(-0.18, 0.18, len(m)), m, s=20, color=BLUE, alpha=0.75,
                   edgecolors=SURF, linewidths=1, zorder=3)
        ax.plot([i - 0.3, i + 0.3], [np.median(m)] * 2, color=INK, linewidth=2, zorder=4)
    ax.set_yscale("log"); ax.set_ylabel("vibration label Mz (log scale)")
    ax.set_xticks(range(len(runs))); ax.set_xticklabels([r for _, r in runs])
    bounds = [0]
    for i in range(1, len(runs)):
        if runs[i][0] != runs[i - 1][0]:
            ax.axvline(i - 0.5, color=GRID, linewidth=1); bounds.append(i)
    bounds.append(len(runs))
    for a, b in zip(bounds[:-1], bounds[1:]):
        ax.text((a + b - 1) / 2, 1.9, nice[runs[a][0]], ha="center", color=INK2, fontsize=9)
    ax.set_ylim(3e-5, 3)
    fig.suptitle("Vibration varies more inside one run than between surfaces", x=0.01, ha="left",
                 fontsize=13, fontweight="bold")
    fig.text(0.01, 0.855, "Each dot = one labelled sample; black line = run median. 85% of the variance is "
             "within runs.\nA predictor told the true surface also fails to beat the average "
             "(RMSE difference +0.0015, 95% CI −0.017 to +0.040).", color=INK2, fontsize=9)
    fig.tight_layout(rect=(0, 0, 1, 0.84))
    fig.savefig(out / "3_why_label_varies.png", dpi=150); plt.close(fig)


def main():
    overwrite = consume_overwrite_flag()
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else REPO / "results" / "20260924_figures"
    guard_outputs([out], overwrite=overwrite)
    out.mkdir(parents=True, exist_ok=True)
    fig1(out); fig2(out); fig3(out)
    print("wrote", *sorted(p.name for p in out.glob("*.png")))


if __name__ == "__main__":
    main()
