#!/usr/bin/env python3
"""Confidence intervals for a finished leave-one-run-out evaluation.

Reads the per-sample out-of-fold predictions that scripts/loro_cv.py leaves in
each fold (``<model>_s<seed>_ev/predictions.json`` and ``ridge.json``), averages
seeds per sample, and bootstraps by RUN (cluster bootstrap): samples within a
run share terrain and timing, so resampling them individually would understate
the uncertainty.

Headline: RMSE and MAE of each model minus the constant predictor's, with 95%
intervals. A model has learned something only if that difference is below zero
with the whole interval below zero. Pooled Spearman is reported with its
interval, alongside the constant's own pooled Spearman -- which is not zero
under leave-one-run-out (it predicts the mean of the OTHER runs), so a model's
rho must be read against it.

Writes ``bootstrap_summary.json`` and ``BOOTSTRAP.md`` in the evaluation dir.
"""
if __package__:
    from .field.output_safety import guard_outputs, add_overwrite_argument
else:
    try:
        from field.output_safety import guard_outputs, add_overwrite_argument
    except ModuleNotFoundError:  # file-based test imports from the repository root
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument

import argparse
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

MODELS = ("resnet18", "dinov2", "dinov3")


def spearman(p, a):
    if len(p) < 3 or np.ptp(p) == 0 or np.ptp(a) == 0:
        return float("nan")
    rp = np.argsort(np.argsort(p)); ra = np.argsort(np.argsort(a))
    return float(np.corrcoef(rp, ra)[0, 1])


def collect(eval_dir, run_of=None):
    """patch_id -> {'run','target','constant', model: pred, 'colour ridge': pred}.

    ``run_of`` (patch_id -> run_id, from the dataset) overrides the run parsed from the
    fold name -- needed when a fold tests several runs (scripts/split_cv.py)."""
    rows = {}
    seeds = defaultdict(lambda: defaultdict(list))
    for fold in sorted(eval_dir.glob("fold_*")):
        run = fold.name.split("_", 2)[2]
        for m in MODELS:
            for f in fold.glob(f"{m}_s*_ev/predictions.json"):
                for r in json.loads(f.read_text()):
                    pid = r["patch_id"]
                    rows.setdefault(pid, {"run": run, "target": r["target"]})
                    rows[pid]["constant"] = r["constant"]
                    seeds[pid][m].append(r[m])
        rj = fold / "ridge.json"
        if rj.exists():
            d = json.loads(rj.read_text())
            for pid, a, p in zip(d["_patch_ids"], d["_act"], d["_pred"]):
                rows.setdefault(pid, {"run": run, "target": a})
                rows[pid]["colour ridge"] = p
    for pid, per in seeds.items():
        for m, v in per.items():
            rows[pid][m] = float(np.mean(v))
    if run_of is not None:
        for pid, r in rows.items():
            r["run"] = run_of[pid]
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("eval_dir", type=Path)
    ap.add_argument("--n-boot", type=int, default=5000)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--dataset", type=Path,
                    help="dataset.json whose run_id defines the bootstrap clusters (default: "
                         "the run in each fold directory's name, as written by loro_cv.py)")
    add_overwrite_argument(ap); a = ap.parse_args(); guard_outputs([a.eval_dir / 'bootstrap_summary.json', a.eval_dir / 'BOOTSTRAP.md'], overwrite=a.overwrite)

    run_of = ({s["patch_id"]: s["run_id"] for s in json.loads(a.dataset.read_text())["samples"]}
              if a.dataset else None)
    rows = collect(a.eval_dir, run_of)
    runs = sorted({r["run"] for r in rows.values()})
    models = [m for m in (*MODELS, "colour ridge") if all(m in r for r in rows.values())]
    by_run = {u: [r for r in rows.values() if r["run"] == u] for u in runs}
    rng = np.random.default_rng(a.seed)

    def stats(sample_rows):
        t = np.array([r["target"] for r in sample_rows])
        c = np.array([r["constant"] for r in sample_rows])
        out = {"constant": {"rmse": float(np.sqrt(np.mean((c - t) ** 2))),
                            "mae": float(np.mean(np.abs(c - t))), "rho": spearman(c, t)}}
        for m in models:
            p = np.array([r[m] for r in sample_rows])
            out[m] = {"rmse": float(np.sqrt(np.mean((p - t) ** 2))),
                      "mae": float(np.mean(np.abs(p - t))), "rho": spearman(p, t)}
        return out

    point = stats(list(rows.values()))
    boot = defaultdict(lambda: defaultdict(list))
    for _ in range(a.n_boot):
        pick = rng.choice(runs, size=len(runs), replace=True)
        sample = [r for u in pick for r in by_run[u]]
        s = stats(sample)
        for m in models:
            boot[m]["d_rmse"].append(s[m]["rmse"] - s["constant"]["rmse"])
            boot[m]["d_mae"].append(s[m]["mae"] - s["constant"]["mae"])
            boot[m]["rho"].append(s[m]["rho"])
        boot["constant"]["rho"].append(s["constant"]["rho"])

    def ci(v):
        # A constant predictor has no rank order: with a single fold (one constant, e.g. a
        # scripts/split_cv.py transfer split) its rho is NaN in every resample -> no interval.
        v = np.asarray(v, float); v = v[np.isfinite(v)]
        if v.size == 0:
            return [float("nan"), float("nan")]
        return [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]

    summary = {"n_samples": len(rows), "n_runs": len(runs), "n_boot": a.n_boot,
               "bootstrap": "cluster by run", "constant": {**point["constant"],
               "rho_ci": ci(boot["constant"]["rho"])}, "models": {}}
    lines = [f"# Bootstrap intervals ({len(rows)} samples, {len(runs)} runs, "
             f"{a.n_boot} cluster-by-run resamples)", "",
             "| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |",
             "|---|---|---|---|---|---|---|---|"]
    for m in models:
        dr = point[m]["rmse"] - point["constant"]["rmse"]
        dm = point[m]["mae"] - point["constant"]["mae"]
        cr, cm, cp = ci(boot[m]["d_rmse"]), ci(boot[m]["d_mae"]), ci(boot[m]["rho"])
        learned = cr[1] < 0 and (cp[0] > 0 or cp[1] < 0)
        summary["models"][m] = {"rmse": point[m]["rmse"], "mae": point[m]["mae"],
                                "d_rmse": dr, "d_rmse_ci": cr, "d_mae": dm, "d_mae_ci": cm,
                                "rho": point[m]["rho"], "rho_ci": cp, "learned": learned}
        lines.append(f"| {m} | {dr:+.5f} | [{cr[0]:+.5f}, {cr[1]:+.5f}] | {dm:+.5f} | "
                     f"[{cm[0]:+.5f}, {cm[1]:+.5f}] | {point[m]['rho']:+.3f} | "
                     f"[{cp[0]:+.2f}, {cp[1]:+.2f}] | {'YES' if learned else 'no'} |")
    c = summary["constant"]
    lines += ["", f"Constant predictor: RMSE {c['rmse']:.5f}, MAE {c['mae']:.5f}, pooled ρ "
              f"{c['rho']:+.3f} [{c['rho_ci'][0]:+.2f}, {c['rho_ci'][1]:+.2f}] -- nonzero by "
              "construction under leave-one-run-out; read model ρ against it.",
              "", "'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero."]
    (a.eval_dir / "bootstrap_summary.json").write_text(json.dumps(summary, indent=2))
    (a.eval_dir / "BOOTSTRAP.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
