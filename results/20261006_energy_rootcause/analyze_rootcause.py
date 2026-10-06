#!/usr/bin/env python3
"""Offline root-cause tests for the substep wheel-energy failure (results/20261006_energy_rootcause/).

Reads existing captures only (listed in the substep-session manifests). Writes rootcause_numbers.json.
Uses the unchanged Capture loader of results/20261003_power_model/validation/analyze_power_validation.py.
No data are modified, rescaled or synthesised.

Tests
  A  per-drive steady-state slope fraction f = (F_trac - F0 - F_acc) / (m g sin(theta)) versus the H5 prediction
     a/((1-a)cos(theta)+a), a = v/4.4704 m/s (Chaos anti-slide blend, PBDSuspensionConstraints.cpp:384-401)
  B  within-drive dependence of f on speed (acceleration phase on the slope included): binned by speed
  C  counter time / substep bookkeeping (H4): counter_time_s vs clock, mean substep dt, substeps per tick
  D  per-wheel split (H3): share of E_trac per wheel on slope and flat
"""
import json, sys
from pathlib import Path
import numpy as np

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "results/20261003_power_model/validation"))
import analyze_power_validation as apv  # noqa: E402

OUT = Path(__file__).resolve().parent
RUNS = REPO / "results/20261003_power_model/validation/runs"
MANIFESTS = ["20261006_162045_s1_bare", "20261006_170513_s2_track_D", "20261006_173136_s2_track_C"]
V_BLEND = 100000.0 / 2236.94185 * 10.0 / 100.0   # 10 mph in m/s (Chaos SlopeSpeedBlendThreshold)
V_FULL = V_BLEND / 10.0                            # 1 mph: below this the push is fully vertical
F0 = {"P_trac_ss": 4.415, "P_shaft_ss": None}       # F0 from the validation report (trac); shaft F0 read below


def h5_fraction(v, cos_t):
    a = np.where(v < V_FULL, 0.0, np.clip(v / V_BLEND, 0, 1))
    return a / ((1 - a) * cos_t + a)


def load(signal):
    caps = []
    for m in MANIFESTS:
        for line in (RUNS / m / "manifest.jsonl").read_text().splitlines():
            rec = json.loads(line)
            try:
                caps.append(apv.Capture(rec, signal))
            except Exception as e:  # report, do not hide
                print("skip", rec["capture"], e)
    return caps


def read_we(path):
    """wheel_energy.txt: line 1 is prose, line 2 the column header."""
    with open(path) as f:
        f.readline(); cols = f.readline().lstrip("#").split()
    data = np.loadtxt(path, comments="#", ndmin=2)
    return {k: data[:, i] for i, k in enumerate(cols)}


def window_rows(c, win=0.5):
    """Non-overlapping windows over the whole drive: force terms per metre."""
    Ecum = c.Ecum
    rows = []
    t = c.t
    for t0 in np.arange(t[0], t[-1] - win, win):
        t1 = t0 + win
        ds = float(np.interp(t1, t, c.s) - np.interp(t0, t, c.s))
        if ds < 0.05:
            continue
        dE = float(np.interp(t1, t, Ecum) - np.interp(t0, t, Ecum))
        dh = float(np.interp(t1, t, c.h) - np.interp(t0, t, c.h))
        v0, v1 = float(np.interp(t0, t, c.v)), float(np.interp(t1, t, c.v))
        rows.append({"t0": t0, "v": ds / win, "F": dE / ds, "F_acc": c.m * (v1 ** 2 - v0 ** 2) / (2 * ds),
                     "F_grav": c.m * c.g * dh / ds, "sin": dh / ds})
    return rows


def main():
    res = {"constants": {"V_full_m_s": V_FULL, "V_blend_m_s": V_BLEND}}
    for signal in ["P_trac_ss", "P_shaft_ss"]:
        caps = load(signal)
        R = {"drives": [], "bins": {}}
        # --- test A: steady part of each slope drive
        flat_F = []
        for c in caps:
            if c.rec.get("test") == "flat" and c.rec.get("controller") == "fixed" and c.rec.get("fixed_throttle") == 0.15:
                st = c.steady()
                if st:
                    sg = c.seg(*st)
                    flat_F.append(sg["E_in"] / sg["dist"] - sg["dKE"] / sg["dist"])
        f0 = float(np.median(flat_F)) if flat_F else 0.0
        R["F0_flat_fixed015_N"] = f0
        allw = []
        for c in caps:
            if c.rec.get("test") != "slope":
                continue
            st = c.steady()
            d = {"capture": c.name, "site": c.rec.get("site"), "dir": c.rec.get("direction"),
                 "throttle": c.rec.get("fixed_throttle"), "controller": c.rec.get("controller")}
            if st:
                sg = c.seg(*st)
                sin_t = sg["dh"] / sg["dist"]
                cos_t = float(np.sqrt(1 - sin_t ** 2))
                fg = c.m * c.g * sin_t
                f = (sg["E_in"] / sg["dist"] - sg["dKE"] / sg["dist"] - f0) / fg
                d.update({"v_steady": sg["vbar"], "grade_deg": float(np.degrees(np.arcsin(sin_t))),
                          "fraction_seen": f, "h5_pred": float(h5_fraction(np.array(sg["vbar"]), cos_t)),
                          "E_in_J": sg["E_in"], "dPE_J": sg["dPE"], "dist_m": sg["dist"]})
            R["drives"].append(d)
            # --- test B: windows incl. acceleration phase (uphill only, grade must be clear)
            if c.rec.get("direction") == "up":
                for w in window_rows(c):
                    if w["sin"] > 0.04:
                        w["frac"] = (w["F"] - w["F_acc"] - f0) / w["F_grav"]
                        w["cos"] = float(np.sqrt(1 - w["sin"] ** 2))
                        allw.append(w)
        if allw:
            v = np.array([w["v"] for w in allw]); fr = np.array([w["frac"] for w in allw])
            cs = np.array([w["cos"] for w in allw])
            edges = [0.0, 0.2, 0.35, 0.447, 0.6, 0.75, 0.82, 0.9, 1.2]
            for lo, hi in zip(edges[:-1], edges[1:]):
                m = (v >= lo) & (v < hi)
                if m.sum() >= 3:
                    R["bins"][f"{lo:.3f}-{hi:.3f}"] = {
                        "n": int(m.sum()), "v_mean": float(v[m].mean()), "frac_median": float(np.median(fr[m])),
                        "frac_iqr": [float(np.percentile(fr[m], 25)), float(np.percentile(fr[m], 75))],
                        "h5_pred_at_v_mean": float(h5_fraction(np.array(v[m].mean()), cs[m].mean()))}
            R["n_windows"] = len(allw)
        res[signal] = R
    # --- test C/D: bookkeeping and per-wheel split from wheel_energy.txt (trac signal)
    book = []
    for c in load("P_trac_ss"):
        we = read_we(c.dir / "Husky1/wheel_energy.txt")
        if "energy_ss_time_s" not in we or len(we["t"]) < 10:
            continue
        dt_clock = float(we["t"][-1] - we["t"][0])
        dT = float(we["energy_ss_time_s"][-1] - we["energy_ss_time_s"][0])
        dN = float(we["energy_ss_substeps"][-1] - we["energy_ss_substeps"][0])
        dK = float(we["energy_ticks"][-1] - we["energy_ticks"][0])
        tr = [float(we[f"energy_ss_trac_wheel_j_{i}"][-1] - we[f"energy_ss_trac_wheel_j_{i}"][0]) for i in range(4)]
        sh = [float(we[f"energy_ss_shaft_wheel_j_{i}"][-1] - we[f"energy_ss_shaft_wheel_j_{i}"][0]) for i in range(4)]
        fps = c.pw.get("fps")
        book.append({"capture": c.name, "test": c.rec.get("test"), "dir": c.rec.get("direction"),
                     "counter_time_over_clock": dT / dt_clock if dt_clock > 0 else None,
                     "mean_substep_dt_ms": 1000 * dT / dN if dN else None,
                     "substeps_per_tick": dN / dK if dK else None,
                     "fps_median": float(np.nanmedian(fps)) if fps is not None else None,
                     "trac_J_per_wheel": tr, "shaft_J_per_wheel": sh})
    res["bookkeeping"] = book
    # --- test E: downhill drives (second speed, brake controller): f = (F0*dist - E_trac) / |dPE|, middle 60 %
    F0t = res["P_trac_ss"]["F0_flat_fixed015_N"]
    down = []
    for c in load("P_trac_ss"):
        if c.rec.get("test") != "slope" or c.rec.get("direction") != "down":
            continue
        mv = c.v > 0.05
        ta, tb = c.t[np.argmax(mv)], c.t[len(mv) - 1 - np.argmax(mv[::-1])]
        sg = c.seg(ta + 0.2 * (tb - ta), ta + 0.8 * (tb - ta))
        sin_t = abs(sg["dh"]) / sg["dist"]
        a = sg["vbar"] / V_BLEND
        down.append({"capture": c.name, "vbar": sg["vbar"], "grade_deg": float(np.degrees(np.arcsin(sin_t))),
                     "E_trac_J": sg["E_in"], "dPE_J": sg["dPE"], "dist_m": sg["dist"],
                     "f_without_F0": -sg["E_in"] / abs(sg["dPE"]),
                     "f_with_F0": (F0t * sg["dist"] - sg["E_in"]) / abs(sg["dPE"]),
                     "h5_pred": a / ((1 - a) * np.sqrt(1 - sin_t ** 2) + a)})
    res["downhill"] = down
    # --- test F: T2 decomposition: acceleration-phase energy vs 1/2 m dv^2, with and without the E_brake term
    t2 = []
    for signal in ["P_trac_ss", "P_shaft_ss"]:
        for c in load(signal):
            if c.rec.get("test") != "flat" or c.rec.get("controller") != "fixed":
                continue
            ph = c.accel_phase(); st = c.steady()
            if not ph or not st:
                continue
            a = c.seg(ph[0], ph[1]); ss = c.seg(*st)
            dv2 = a["v1"] ** 2 - a["v0"] ** 2
            t2.append({"signal": signal, "capture": c.name, "throttle": c.rec.get("fixed_throttle"),
                       "E_in_J": a["E_in"], "E_brake_J": a["E_brake"], "half_m_dv2_J": 0.5 * c.m * dv2,
                       "ratio_as_registered": 2 * (a["E_in"] - a["E_brake"] - ss["F_res"] * a["dist"] - a["dPE"]) / dv2 / c.m,
                       "ratio_without_E_brake": 2 * (a["E_in"] - ss["F_res"] * a["dist"] - a["dPE"]) / dv2 / c.m})
    res["t2_decomposition"] = t2
    (OUT / "rootcause_numbers.json").write_text(json.dumps(res, indent=1, default=float))
    # console summary
    for signal in ["P_trac_ss", "P_shaft_ss"]:
        R = res[signal]
        print(f"== {signal}: F0(flat, thr 0.15) = {R['F0_flat_fixed015_N']:.2f} N")
        for d in R["drives"]:
            if "fraction_seen" in d:
                print(f"  {d['site']} {d['dir']:4s} thr={d['throttle']} ctl={d['controller']:5s} v={d['v_steady']:.3f} "
                      f"grade={d['grade_deg']:.2f} f={d['fraction_seen']:.3f} H5={d['h5_pred']:.3f}")
        for k, b in R["bins"].items():
            print(f"  bin v {k}: n={b['n']} v={b['v_mean']:.3f} f_med={b['frac_median']:.3f} "
                  f"IQR={b['frac_iqr'][0]:.3f}..{b['frac_iqr'][1]:.3f} H5={b['h5_pred_at_v_mean']:.3f}")
    for d in res["downhill"]:
        print(f"  DOWN {d['capture'][:40]} v={d['vbar']:.3f} grade={d['grade_deg']:.2f} f={d['f_without_F0']:.3f}..{d['f_with_F0']:.3f} H5={d['h5_pred']:.3f}")
    for r in res["t2_decomposition"]:
        print(f"  T2 {r['signal']} {r['capture'][16:40]} thr={r['throttle']} E={r['E_in_J']:.0f} Ebrake={r['E_brake_J']:.0f} "
              f"KE={r['half_m_dv2_J']:.0f} ratio_reg={r['ratio_as_registered']:.3f} ratio_noEb={r['ratio_without_E_brake']:.3f}")
    for b in book:
        print(f"  {b['capture'][:40]:40s} {b['test']:8s} T/clock={b['counter_time_over_clock']:.4f} "
              f"dt={b['mean_substep_dt_ms']:.2f}ms ss/tick={b['substeps_per_tick']:.3f} fps={b['fps_median']:.1f} "
              f"trac/wheel={[round(x) for x in b['trac_J_per_wheel']]}")


if __name__ == "__main__":
    main()
