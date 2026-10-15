#!/usr/bin/env python3
"""L7: score the online-learning comparison under PROTOCOL.md (SIMULATION). Run with .venv-terrain/bin/python.

Reads the 6 runs experiments/*_explore_B4_{off,on}{east,centre,west}/ (latest of each tag), their legs.csv and
summary.json. Writes scores.json, RESULTS_TABLE.md and learning.png (absolute % error of the prediction used for each
leg, by leg number, OFF vs ON, for time and energy). Stuck legs are excluded from errors (counted separately).
"""
import csv
import glob
import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).resolve().parent
REPO = OUT.parents[1]
STARTS = ["east", "centre", "west"]


def latest(tag):
    runs = sorted(glob.glob(str(REPO / f"experiments/*_explore_B4_{tag}")))
    return Path(runs[-1]) if runs else None


def main():
    data, summ = {}, {}
    for cond in ("off", "on"):
        for s in STARTS:
            d = latest(f"{cond}{s}")
            if d is None or not (d / "legs.csv").exists():
                print("missing", cond, s); continue
            rows = list(csv.DictReader((d / "legs.csv").open()))
            data[(cond, s)] = rows
            summ[(cond, s)] = json.loads((d / "summary.json").read_text()) | {"run": d.name}
    sc = {"runs": {f"{c}/{s}": v["run"] for (c, s), v in summ.items()}}
    table = ["| start | condition | legs | stuck | mean abs T err legs 1-2 | legs 5+ | mean abs E err legs 1-2 | legs 5+ | returned | water | area m² | energy kJ |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    pooled = {c: {"T": {"early": [], "late": []}, "E": {"early": [], "late": []}} for c in ("off", "on")}
    for s in STARTS:
        for c in ("off", "on"):
            rows = data.get((c, s), [])
            ok = [r for r in rows if r["stuck"] != "True"]
            e = {q: {"early": [abs(float(r[f"err_{q}_used_pct"])) for r in ok if int(r["leg"]) <= 2],
                     "late": [abs(float(r[f"err_{q}_used_pct"])) for r in ok if int(r["leg"]) >= 5]} for q in ("T", "E")}
            for q in e:
                for p in e[q]:
                    pooled[c][q][p] += e[q][p]
            m = lambda v: f"{np.mean(v):.1f} % (n={len(v)})" if v else "—"
            su = summ.get((c, s), {})
            table.append(f"| {s} | {c.upper()} | {len(rows)} | {len(rows) - len(ok)} | {m(e['T']['early'])} | {m(e['T']['late'])} | "
                         f"{m(e['E']['early'])} | {m(e['E']['late'])} | {su.get('returned_within_allowance')} | "
                         f"{su.get('water_cells_on_trail')} | {su.get('area_m2', float('nan')):.0f} | {su.get('energy_kj', float('nan')):.1f} |")
    res = {}
    for q in ("T", "E"):
        off, on = pooled["off"][q]["late"], pooled["on"][q]["late"]
        res[q] = {"off_late_mean_abs_pct": float(np.mean(off)) if off else None, "on_late_mean_abs_pct": float(np.mean(on)) if on else None,
                  "off_early": float(np.mean(pooled["off"][q]["early"])) if pooled["off"][q]["early"] else None,
                  "on_early": float(np.mean(pooled["on"][q]["early"])) if pooled["on"][q]["early"] else None,
                  "n_off_late": len(off), "n_on_late": len(on)}
    safe = all(summ.get(("on", s), {}).get("water_cells_on_trail", 1) == 0 for s in STARTS) and \
        all((not summ.get(("off", s), {}).get("returned_within_allowance")) or summ.get(("on", s), {}).get("returned_within_allowance") for s in STARTS)
    res["success"] = bool(res["T"]["on_late_mean_abs_pct"] is not None and res["E"]["on_late_mean_abs_pct"] is not None
                          and res["T"]["on_late_mean_abs_pct"] < res["T"]["off_late_mean_abs_pct"]
                          and res["E"]["on_late_mean_abs_pct"] < res["E"]["off_late_mean_abs_pct"] and safe)
    res["safety_no_worse"] = bool(safe)
    sc["pooled"] = res
    (OUT / "scores.json").write_text(json.dumps(sc, indent=1))
    (OUT / "RESULTS_TABLE.md").write_text("\n".join(table) + "\n")
    print("\n".join(table)); print(json.dumps(res, indent=1))
    # chart
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.2), sharex=True)
    col = {"off": "#8a8f98", "on": "#2a6fdb"}
    for ax, q, name in zip(axs, ("T", "E"), ("time", "energy (modelled)")):
        for c in ("off", "on"):
            pts = [(int(r["leg"]), abs(float(r[f"err_{q}_used_pct"]))) for s in STARTS for r in data.get((c, s), []) if r["stuck"] != "True"]
            if not pts:
                continue
            xs = np.array([p[0] for p in pts]); ys = np.array([p[1] for p in pts])
            ax.scatter(xs + (0.12 if c == "on" else -0.12), ys, s=18, color=col[c], alpha=0.5)
            legs = sorted(set(xs))
            ax.plot(legs, [ys[xs == l].mean() for l in legs], color=col[c], lw=2,
                    label=f"learning {'ON' if c == 'on' else 'OFF'} (mean per leg)")
        ax.set_title(f"Prediction error of {name} per leg"); ax.set_xlabel("leg number in the mission")
        ax.set_ylabel("absolute error (%)"); ax.grid(alpha=0.3); ax.legend(frameon=False)
    fig.suptitle("SIMULATION · Lake_Showcase · B4, 40 kJ · 3 starts · energy modelled", fontsize=10)
    fig.tight_layout(); fig.savefig(OUT / "learning.png", dpi=120)
    print("wrote", OUT / "learning.png")


if __name__ == "__main__":
    main()
