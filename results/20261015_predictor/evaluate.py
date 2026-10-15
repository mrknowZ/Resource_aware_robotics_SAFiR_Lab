#!/usr/bin/env python3
"""C3-C5: fit and score predictor f under PROTOCOL.md (SIMULATION, 2026-10-15). numpy only (no scikit-learn here).

Run: .venv-terrain/bin/python results/20261015_predictor/evaluate.py
Writes: predictions.csv (held-out predictions, every split/model/target), scores.json, RESULTS_TABLE.md.
"""
import csv
import json
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parent
LAKE = OUT.parents[0] / "20261014_sim_readings/lake"
TARGETS = ["out_T_s", "out_dv", "out_Mz", "out_Momega", "out_tilt_max_deg", "out_d_min_m", "out_area_new_m2", "E_model_J"]
AREAS = {"L1": "east", "L2": "east", "L3": "east", "L4": "west", "L5": "west", "L6": "west", "L7": "beach", "L8": "beach"}
ALPHAS = [0.1, 1, 10, 100, 1000]
K_PCA = 16
rng = np.random.default_rng(0)


def load():
    segs = list(csv.DictReader((LAKE / "readings_segments.csv").open()))
    f = np.load(OUT / "features.npz")
    idx = {s: i for i, s in enumerate(f["seg_id"])}
    rows = []
    for s in segs:
        sid = f"{s['drive']}_k{int(s['k']):02d}"
        if s["phase"] != "cruise" or s["capture_gate_failures"] or sid not in idx:
            continue
        rows.append(s | {"sid": sid, "fi": idx[sid]})
    D = {"lane": np.array([r["lane"] for r in rows]), "drive": np.array([r["drive"] for r in rows]),
         "surface": np.array([r["surface"] for r in rows]), "v": np.array([float(r["in_v_ref"]) for r in rows]),
         "Y": np.array([[float(r[t]) for t in TARGETS] for r in rows]), "sid": [r["sid"] for r in rows],
         "dinov2": f["dinov2"][[r["fi"] for r in rows]], "resnet18": f["resnet18"][[r["fi"] for r in rows]]}
    D["area"] = np.array([AREAS[l] for l in D["lane"]])
    return D


def speed_X(v):
    return np.c_[np.ones_like(v), v, v ** 2]


def lstsq(X, y, alpha=0.0):
    A = X.T @ X + alpha * np.diag([0.0] + [1.0] * (X.shape[1] - 1))
    return np.linalg.solve(A, X.T @ y)


def img_design(F_tr, F_te, v_tr, v_te):
    mu, sd = F_tr.mean(0), F_tr.std(0) + 1e-8
    Z_tr, Z_te = (F_tr - mu) / sd, (F_te - mu) / sd
    U, S, Vt = np.linalg.svd(Z_tr, full_matrices=False)
    P = Vt[:K_PCA].T
    A_tr, A_te = np.c_[Z_tr @ P, v_tr, v_tr ** 2], np.c_[Z_te @ P, v_te, v_te ** 2]
    m, s = A_tr.mean(0), A_tr.std(0) + 1e-8
    return np.c_[np.ones(len(A_tr)), (A_tr - m) / s], np.c_[np.ones(len(A_te)), (A_te - m) / s]


def fit_predict(model, D, tr, te, j):
    y = D["Y"][tr, j]
    if model == "const":
        return np.full(te.sum(), y.mean())
    if model == "speed":
        return speed_X(D["v"][te]) @ lstsq(speed_X(D["v"][tr]), y)
    if model == "oracle":
        sp = speed_X(D["v"][te]) @ lstsq(speed_X(D["v"][tr]), y)
        out = []
        for k, (s, v) in enumerate(zip(D["surface"][te], D["v"][te])):
            m = tr & (D["surface"] == s) & (D["v"] == v)
            out.append(D["Y"][m, j].mean() if m.sum() >= 3 else sp[k])
        return np.array(out)
    F = D[model.split("+")[0]]
    # inner leave-one-lane-out on the training fold to choose alpha
    best, best_a = np.inf, ALPHAS[0]
    lanes_tr = np.unique(D["lane"][tr])
    for a in ALPHAS:
        err = []
        for l in lanes_tr:
            itr, ite = tr & (D["lane"] != l), tr & (D["lane"] == l)
            Xa, Xb = img_design(F[itr], F[ite], D["v"][itr], D["v"][ite])
            err.append(((Xb @ lstsq(Xa, D["Y"][itr, j], a) - D["Y"][ite, j]) ** 2).sum())
        if sum(err) < best:
            best, best_a = sum(err), a
    Xa, Xb = img_design(F[tr], F[te], D["v"][tr], D["v"][te])
    return Xb @ lstsq(Xa, y, best_a)


def boot_diff(err_m, err_r, drives, n=2000):
    ud = np.unique(drives); g = {d: np.where(drives == d)[0] for d in ud}
    out = []
    for _ in range(n):
        idx = np.concatenate([g[d] for d in rng.choice(ud, len(ud))])
        out.append(np.sqrt(np.mean(err_m[idx] ** 2)) - np.sqrt(np.mean(err_r[idx] ** 2)))
    return np.percentile(out, [2.5, 97.5]).tolist()


def main():
    D = load()
    n = len(D["v"])
    print(f"rows {n} (cruise, gate-passing, with patch); lanes {sorted(set(D['lane']))}; surfaces "
          f"{dict(zip(*np.unique(D['surface'], return_counts=True)))}")
    for j, t in enumerate(TARGETS):
        y = D["Y"][:, j]
        print(f"  {t:18s} mean {y.mean():.4g} sd {y.std():.4g} min {y.min():.4g} max {y.max():.4g}")
    models = ["const", "speed", "oracle", "dinov2+speed", "resnet18+speed"]
    splits = {"lane_out": D["lane"], "area_out": D["area"]}
    preds, scores = [], {}
    for sname, groups in splits.items():
        for j, t in enumerate(TARGETS):
            P = {m: np.full(n, np.nan) for m in models}
            for g in np.unique(groups):
                te = groups == g; tr = ~te
                for m in models:
                    P[m][te] = fit_predict(m, D, tr, te, j)
            y = D["Y"][:, j]
            err = {m: P[m] - y for m in models}
            rmse = {m: float(np.sqrt(np.mean(err[m] ** 2))) for m in models}
            res = {"rmse": rmse}
            for m in ("dinov2+speed", "resnet18+speed"):
                for ref in ("const", "speed", "oracle"):
                    res[f"{m}_minus_{ref}_ci"] = boot_diff(err[m], err[ref], D["drive"])
                res[f"{m}_PASS_vs_speed"] = res[f"{m}_minus_speed_ci"][1] < 0
            res["speed_minus_const_ci"] = boot_diff(err["speed"], err["const"], D["drive"])
            scores[f"{sname}/{t}"] = res
            for i in range(n):
                preds.append({"split": sname, "target": t, "sid": D["sid"][i], "lane": D["lane"][i], "y": y[i],
                              **{m: P[m][i] for m in models}})
    (OUT / "scores.json").write_text(json.dumps(scores, indent=1))
    with (OUT / "predictions.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(preds[0])); w.writeheader(); w.writerows(preds)
    lines = ["| split | target | const | speed | oracle | dinov2+speed | resnet18+speed | dinov2 − speed [95% CI] | resnet18 − speed [95% CI] | pass (d2 / r18) |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for k, r in scores.items():
        s, t = k.split("/"); R = r["rmse"]
        ci = lambda m: "[{:+.3g}, {:+.3g}]".format(*r[f"{m}_minus_speed_ci"])
        lines.append(f"| {s} | {t} | {R['const']:.4g} | {R['speed']:.4g} | {R['oracle']:.4g} | {R['dinov2+speed']:.4g} | "
                     f"{R['resnet18+speed']:.4g} | {ci('dinov2+speed')} | {ci('resnet18+speed')} | "
                     f"{'PASS' if r['dinov2+speed_PASS_vs_speed'] else 'fail'} / {'PASS' if r['resnet18+speed_PASS_vs_speed'] else 'fail'} |")
    (OUT / "RESULTS_TABLE.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
