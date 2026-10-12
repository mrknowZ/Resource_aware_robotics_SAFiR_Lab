#!/usr/bin/env python3
"""Drone view vs front-camera (BEV) view on IDENTICAL samples: the paper's main comparison (arXiv 2409.18253, Table I).

  compare_views.py --drone EVAL_DIR --front EVAL_DIR --dataset DATASET_JSON --out DIR [--surfaces SURFACE_LABELS_JSON]

Both evaluation folders come from loro_cv.py / split_cv.py on the paired datasets made by pair_view_datasets.py (same
patch ids, same labels, same folds). Predictions are read with bootstrap_eval.collect (seeds averaged per sample).
Per model: RMSE of each view, the difference RMSE_front - RMSE_drone (> 0: the drone view is better), the paper's
improvement figure 100 * (RMSE_front - RMSE_drone) / RMSE_front, and a 95 % cluster-bootstrap interval by run
(resampling whole runs; both views use the same resampled samples, so the comparison is paired). Also per surface.
Refuses if the two views do not hold exactly the same samples with the same targets.
Output: <out>/view_comparison.json and VIEW_COMPARISON.md.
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
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bootstrap_eval import MODELS, collect  # noqa: E402


def rmse(p, a):
    return float(np.sqrt(np.mean((np.asarray(p) - np.asarray(a)) ** 2)))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--drone", type=Path, required=True)
    ap.add_argument("--front", type=Path, required=True)
    ap.add_argument("--dataset", type=Path, required=True, help="dataset.json defining run clusters (either view)")
    ap.add_argument("--surfaces", type=Path, default=None, help="surface_labels.json for per-surface tables")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--registration", type=Path, nargs="+", default=None,
                    help="pc_registration_check.py outputs: keep only samples whose DRONE source frame error is "
                         "<= --max-frame-err-m (the front view's camera pose is exact in simulation, the drone's is not)")
    ap.add_argument("--max-frame-err-m", type=float, default=1.0)
    ap.add_argument("--n-boot", type=int, default=5000)
    ap.add_argument("--seed", type=int, default=0)
    add_overwrite_argument(ap)
    a = ap.parse_args()
    guard_outputs([a.out], overwrite=a.overwrite)
    run_of = {s["patch_id"]: s["run_id"] for s in json.loads(a.dataset.read_text())["samples"]}
    dr, fr = collect(a.drone, run_of), collect(a.front, run_of)
    if set(dr) != set(fr):
        sys.exit(f"views differ in samples: {len(set(dr) ^ set(fr))} not shared")
    bad = [p for p in dr if abs(dr[p]["target"] - fr[p]["target"]) > 1e-9]
    if bad:
        sys.exit(f"{len(bad)} samples have different targets in the two views")
    surf = {}
    if a.surfaces:
        surf = {k: v["surface"] for k, v in json.loads(a.surfaces.read_text())["labels"].items()}
    pids = sorted(dr)
    subset_note = "all samples"
    if a.registration:
        err = {s["patch_id"]: s.get("frame_err_m") for f in a.registration
               for s in json.loads(f.read_text())["samples"]}
        missing = [p for p in pids if p not in err]
        if missing:
            sys.exit(f"{len(missing)} samples have no registration record")
        pids = [p for p in pids if err[p] is not None and err[p] <= a.max_frame_err_m]
        subset_note = f"drone frame error <= {a.max_frame_err_m} m ({len(pids)} of {len(dr)} samples)"
    runs = sorted({dr[p]["run"] for p in pids})
    idx_by_run = {u: np.array([i for i, p in enumerate(pids) if dr[p]["run"] == u]) for u in runs}
    tgt = np.array([dr[p]["target"] for p in pids])
    models = [m for m in (*MODELS, "colour ridge") if all(m in dr[p] and m in fr[p] for p in pids)]
    rng = np.random.default_rng(a.seed)
    boots = [np.concatenate([idx_by_run[u] for u in rng.choice(runs, len(runs))]) for _ in range(a.n_boot)]
    const = np.array([dr[p]["constant"] for p in pids])
    out = {"subset": subset_note, "n_samples": len(pids), "n_runs": len(runs), "n_boot": a.n_boot, "constant_rmse": rmse(const, tgt),
           "drone_eval": str(a.drone), "front_eval": str(a.front), "models": {}}

    def compare(mask):
        res = {}
        for m in models:
            pd_ = np.array([dr[p][m] for p in pids]); pf = np.array([fr[p][m] for p in pids])
            rd, rf = rmse(pd_[mask], tgt[mask]), rmse(pf[mask], tgt[mask])
            diffs = []
            for b in boots:
                b = b[mask[b]]
                if len(b):
                    diffs.append(rmse(pf[b], tgt[b]) - rmse(pd_[b], tgt[b]))
            lo, hi = np.percentile(diffs, [2.5, 97.5])
            res[m] = {"rmse_drone": rd, "rmse_front": rf, "front_minus_drone": rf - rd,
                      "ci95": [float(lo), float(hi)], "drone_improvement_pct": 100 * (rf - rd) / rf,
                      "drone_better": bool(lo > 0), "front_better": bool(hi < 0)}
        return res

    allmask = np.ones(len(pids), bool)
    out["models"] = compare(allmask)
    if surf:
        out["by_surface"] = {}
        for s in sorted({surf[p] for p in pids}):
            mask = np.array([surf[p] == s for p in pids])
            out["by_surface"][s] = {"n": int(mask.sum()), "constant_rmse": rmse(const[mask], tgt[mask]),
                                    "models": compare(mask)}
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "view_comparison.json").write_text(json.dumps(out, indent=1))
    lines = [f"# Drone vs front camera (BEV), identical samples — {a.drone.name} / {a.front.name}", "",
             f"Subset: {subset_note}. {len(pids)} samples, {len(runs)} runs, {a.n_boot} cluster-by-run resamples (paired). Constant RMSE "
             f"{out['constant_rmse']:.3f}. Difference = RMSE_front − RMSE_drone (> 0: drone better).", "",
             "| Model | RMSE drone | RMSE front | front − drone [95 % CI] | drone improvement | verdict |",
             "|---|---|---|---|---|---|"]
    for m, r in out["models"].items():
        v = "drone better" if r["drone_better"] else "front better" if r["front_better"] else "no reliable difference"
        lines.append(f"| {m} | {r['rmse_drone']:.3f} | {r['rmse_front']:.3f} | {r['front_minus_drone']:+.3f} "
                     f"[{r['ci95'][0]:+.3f}, {r['ci95'][1]:+.3f}] | {r['drone_improvement_pct']:+.1f} % | {v} |")
    if surf:
        lines += ["", "Per surface (same resamples, restricted to the surface):", "",
                  "| Surface | n | Model | RMSE drone | RMSE front | front − drone [95 % CI] |", "|---|---|---|---|---|---|"]
        for s, d in out["by_surface"].items():
            for m, r in d["models"].items():
                lines.append(f"| {s} | {d['n']} | {m} | {r['rmse_drone']:.3f} | {r['rmse_front']:.3f} | "
                             f"{r['front_minus_drone']:+.3f} [{r['ci95'][0]:+.3f}, {r['ci95'][1]:+.3f}] |")
    (a.out / "VIEW_COMPARISON.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines[:4 + len(out["models"]) + 2]))


if __name__ == "__main__":
    main()
