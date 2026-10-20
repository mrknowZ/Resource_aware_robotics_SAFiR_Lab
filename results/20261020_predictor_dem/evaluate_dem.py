#!/usr/bin/env python3
"""Fit and score predictor f with the height map added to the UAV input, under PROTOCOL.md (SIMULATION, 2026-10-20).

Reuses results/20261015_predictor/evaluate.py unchanged (rows, const/speed/oracle/image models, alpha grid, bootstrap)
and adds dem+speed, dinov2+dem+speed, resnet18+dem+speed.
Run: .venv-terrain/bin/python results/20261020_predictor_dem/evaluate_dem.py
Writes (this folder): predictions.csv, scores.json, RESULTS_TABLE.md.
"""
import csv
import importlib.util
import json
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("ev15", OUT.parent / "20261015_predictor/evaluate.py")
ev = importlib.util.module_from_spec(spec); spec.loader.exec_module(ev)
TARGETS = ev.TARGETS
BASE = ["const", "speed", "oracle", "dinov2+speed", "resnet18+speed"]
NEW = ["dem+speed", "dinov2+dem+speed", "resnet18+dem+speed"]


def load():
    D = ev.load()
    f = np.load(OUT / "dem_features.npz")
    idx = {s: i for i, s in enumerate(f["seg_id"])}
    D["dem"] = f["dem4"][[idx[s] for s in D["sid"]]]
    keep = np.isfinite(D["dem"]).all(1)
    print(f"rows {len(keep)}, with complete DEM patch {keep.sum()}, dropped {(~keep).sum()}")
    return {k: (v[keep] if isinstance(v, np.ndarray) else [x for x, m in zip(v, keep) if m]) for k, v in D.items()}


def design(D, model, tr, te):
    """Columns: [PCA16(image)] + DEM4 + v, v^2; standardised on the training fold."""
    v = D["v"]
    parts_tr, parts_te = [], []
    img = model.split("+")[0] if model.split("+")[0] in ("dinov2", "resnet18") else None
    if img:
        Xa, Xb = ev.img_design(D[img][tr], D[img][te], v[tr], v[te])   # [1, PCA16, v, v^2] standardised
        parts_tr.append(Xa[:, 1:-2]); parts_te.append(Xb[:, 1:-2])
    parts_tr += [D["dem"][tr], np.c_[v[tr], v[tr] ** 2]]
    parts_te += [D["dem"][te], np.c_[v[te], v[te] ** 2]]
    A_tr, A_te = np.hstack(parts_tr), np.hstack(parts_te)
    m, s = A_tr.mean(0), A_tr.std(0) + 1e-8
    return np.c_[np.ones(len(A_tr)), (A_tr - m) / s], np.c_[np.ones(len(A_te)), (A_te - m) / s]


def fit_predict(model, D, tr, te, j):
    if model in BASE:
        return ev.fit_predict(model, D, tr, te, j)
    best, best_a = np.inf, ev.ALPHAS[0]
    for a in ev.ALPHAS:                                   # inner leave-one-lane-out on the training fold
        err = 0.0
        for l in np.unique(D["lane"][tr]):
            itr, ite = tr & (D["lane"] != l), tr & (D["lane"] == l)
            Xa, Xb = design(D, model, itr, ite)
            err += ((Xb @ ev.lstsq(Xa, D["Y"][itr, j], a) - D["Y"][ite, j]) ** 2).sum()
        if err < best:
            best, best_a = err, a
    Xa, Xb = design(D, model, tr, te)
    return Xb @ ev.lstsq(Xa, D["Y"][tr, j], best_a)


def main():
    D = load()
    n = len(D["v"])
    models = BASE + NEW
    pairs = [("dem+speed", "speed"), ("dem+speed", "const"), ("dem+speed", "oracle"),
             ("dinov2+speed", "speed"), ("resnet18+speed", "speed"),
             ("dinov2+dem+speed", "dem+speed"), ("resnet18+dem+speed", "dem+speed"),
             ("dem+speed", "dinov2+speed"), ("dem+speed", "resnet18+speed")]
    preds, scores = [], {}
    for sname, groups in {"lane_out": D["lane"], "area_out": D["area"]}.items():
        for j, t in enumerate(TARGETS):
            P = {m: np.full(n, np.nan) for m in models}
            for g in np.unique(groups):
                te = groups == g
                for m in models:
                    P[m][te] = fit_predict(m, D, ~te, te, j)
            y = D["Y"][:, j]
            err = {m: P[m] - y for m in models}
            res = {"rmse": {m: float(np.sqrt(np.mean(err[m] ** 2))) for m in models}}
            for a, b in pairs:
                res[f"{a}_minus_{b}_ci"] = ev.boot_diff(err[a], err[b], D["drive"])
            res["PASS_dem_vs_speed"] = res["dem+speed_minus_speed_ci"][1] < 0
            for im in ("dinov2", "resnet18"):
                res[f"PASS_{im}_adds_to_dem"] = res[f"{im}+dem+speed_minus_dem+speed_ci"][1] < 0
            scores[f"{sname}/{t}"] = res
            preds += [{"split": sname, "target": t, "sid": D["sid"][i], "lane": D["lane"][i], "y": y[i],
                       **{m: P[m][i] for m in models}} for i in range(n)]
    (OUT / "scores.json").write_text(json.dumps(scores, indent=1))
    with (OUT / "predictions.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(preds[0])); w.writeheader(); w.writerows(preds)
    ci = lambda r, a, b: "[{:+.3g}, {:+.3g}]".format(*r[f"{a}_minus_{b}_ci"])
    lines = ["| split | target | const | speed | oracle | d2+speed | r18+speed | **dem+speed** | d2+dem+speed | r18+dem+speed "
             "| dem − speed [95% CI] | d2+dem − dem | r18+dem − dem | pass dem / d2 adds / r18 adds |",
             "|" + "---|" * 14]
    for k, r in scores.items():
        s, t = k.split("/"); R = r["rmse"]
        pf = lambda b: "PASS" if b else "fail"
        lines.append(f"| {s} | {t} | " + " | ".join(f"{R[m]:.4g}" for m in models) + f" | {ci(r, 'dem+speed', 'speed')} | "
                     f"{ci(r, 'dinov2+dem+speed', 'dem+speed')} | {ci(r, 'resnet18+dem+speed', 'dem+speed')} | "
                     f"{pf(r['PASS_dem_vs_speed'])} / {pf(r['PASS_dinov2_adds_to_dem'])} / {pf(r['PASS_resnet18_adds_to_dem'])} |")
    (OUT / "RESULTS_TABLE.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
