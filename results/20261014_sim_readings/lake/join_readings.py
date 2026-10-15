#!/usr/bin/env python3
"""B3: one readings table per 2.5 m segment and per drive (SIMULATION, Lake_Showcase, simulated Husky; 2026-10-14).

Joins, for every segment of labels/segments.csv and every drive of labels/drives.csv:
  outcomes   (trajectory_outcomes.py)    T = dt_s, v_real, dv, Mz, Momega, tilt, grade, d_min, area_new_m2, flags
  battery    (sim_battery.py, MODELLED)  E_model_J = integral of terminal V*I over [t0, t1], SoC drop, mean P_elec
  resources  (resource_logger.py)        mean / max CPU %, GPU %, GPU W, GPU / CPU temperature over the same span
  inputs     the supervisor's inputs: lane, v_ref (x-dot), segment start/end N,E (x, for cutting the drone patch),
             kappa_ref; the drone image itself is cut in phase C
  gates      the capture's check.json gate failures (kept, flagged; never dropped)

Times: capture streams use the simulator clock (clock_reference.txt t0_ns). Resource rows use Unix time. The offset
sim -> Unix is measured per capture as (folder start time from its name, local time) - (first pose time); its
spread is reported. Resources are whole-machine load, so they describe the simulator + capture, not the robot.
Usage: python3 results/20261014_sim_readings/lake/join_readings.py
"""
import csv
import json
import re
from datetime import datetime
from pathlib import Path

import numpy as np

D = Path(__file__).resolve().parent
REPO = D.parents[2]
RUNS = sorted((D / "runs").glob("2026*"))


def load_resources():
    rows = []
    for r in RUNS:
        f = r / "resources.csv"
        if f.exists():
            rows += [{k: (float(v) if v not in ("", None) else np.nan) for k, v in x.items()} for x in csv.DictReader(f.open())]
    rows.sort(key=lambda x: x["t_unix"])
    return {k: np.array([x[k] for x in rows]) for k in rows[0]}


def manifest():
    out = {}
    for r in RUNS:
        for line in (r / "manifest.jsonl").open():
            m = json.loads(line)
            out[Path(m["capture"]).name] = m
    return out


def span_stats(res, t0, t1):
    k = (res["t_unix"] >= t0) & (res["t_unix"] <= t1)
    if not k.any():                                   # span shorter than one sample: nearest row
        k = np.zeros_like(res["t_unix"], bool); k[np.argmin(abs(res["t_unix"] - (t0 + t1) / 2))] = True
    f = lambda c, op: float(op(res[c][k])) if np.isfinite(res[c][k]).any() else None
    return {"cpu_pct_mean": f("cpu_pct", np.nanmean), "gpu_util_pct_mean": f("gpu_util_pct", np.nanmean),
            "gpu_power_w_mean": f("gpu_power_w", np.nanmean), "gpu_temp_c_max": f("gpu_temp_c", np.nanmax),
            "cpu_tctl_c_max": f("cpu_tctl_c", np.nanmax), "ram_used_gb_mean": f("ram_used_gb", np.nanmean),
            "res_rows": int(k.sum())}


def battery_window(b, t0, t1):
    t, p = b["t"], b["p_elec_w"]
    k = (t >= t0) & (t <= t1)
    if k.sum() < 2:
        return {"E_model_J": None, "P_elec_mean_W": None, "soc_drop": None}
    e = float(np.trapz(b["voltage_v"][k] * b["current_a"][k], t[k]))
    return {"E_model_J": e, "P_elec_mean_W": float(np.mean(p[k])),
            "soc_drop": float(b["soc"][k][0] - b["soc"][k][-1])}


def main():
    res, man = load_resources(), manifest()
    segs = list(csv.DictReader((D / "labels/segments.csv").open()))
    drives = list(csv.DictReader((D / "labels/drives.csv").open()))
    cap_of = {d["drive"]: d["capture"] for d in drives}
    plan = json.loads((D / "layout/drive_plan.json").read_text())["paths"]
    info, offsets = {}, []
    for drv, cap in cap_of.items():
        c = REPO / cap
        b = np.genfromtxt(c / "Husky1/battery_model.csv", delimiter=",", names=True, dtype=None, encoding=None)
        bat = {k: np.asarray(b[k], float) for k in ("t", "p_elec_w", "voltage_v", "current_a", "soc")}
        t0_ns = int(re.search(r"t0_ns = (\d+)", (c / "clock_reference.txt").read_text()).group(1))
        pose_t0 = float(np.loadtxt(c / "Husky1/pose_world_frame.txt", ndmin=2)[0, 0])
        start_local = datetime.strptime(c.name[:15], "%Y%m%d_%H%M%S").timestamp()   # folder name, local time
        off = t0_ns / 1e9
        offsets.append(start_local - (off + pose_t0))
        chk = json.loads((c / "check.json").read_text())
        m = man.get(c.name, {})
        info[drv] = {"bat": bat, "off": off, "gates": ";".join(chk.get("gate_failures") or []), "m": m}
    offsets = np.array(offsets)
    out = []
    for s in segs:
        d = info[s["drive"]]; m = d["m"]
        t0, t1 = float(s["t0"]), float(s["t1"])
        lane = m.get("lane")
        row = {"drive": s["drive"], "lane": lane, "area": m.get("area"), "repeat": m.get("repeat"),
               "k": s["k"], "phase": s["phase"], "surface": s["surface"],
               "in_v_ref": s["v_ref"], "in_kappa_ref": s["kappa_ref"], "in_n_mid": s["n_mid"], "in_e_mid": s["e_mid"],
               "out_T_s": s["dt_s"], "out_v_real": s["v_real"], "out_dv": s["dv"], "out_Mz": s["Mz"],
               "out_Momega": s["Momega"], "out_tilt_max_deg": s["tilt_max"], "out_grade_deg": s["grade_deg"],
               "out_d_min_m": s["d_min"], "out_area_new_m2": s["area_new_m2"], "flags": s["flags"],
               "capture_gate_failures": d["gates"]}
        row.update(battery_window(d["bat"], t0, t1))
        row.update(span_stats(res, d["off"] + t0, d["off"] + t1))
        out.append(row)
    with (D / "readings_segments.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    dout = []
    for dr in drives:
        d = info[dr["drive"]]; m = d["m"]; b = d["bat"]
        t_lo, t_hi = float(b["t"][0]), float(b["t"][-1])
        row = {"drive": dr["drive"], "lane": m.get("lane"), "area": m.get("area"), "repeat": m.get("repeat"),
               "in_v_ref": dr["v_ref"], "out_T_s": dr["T_s"], "out_L_m": dr["L_m"], "completed": dr["completed"],
               "stuck": dr["stuck"], "out_area_m2": dr["area_m2"], "out_d_min_m": dr["d_min_m"],
               "out_tilt_max_deg": dr["tilt_max"], "out_time_lost_s": dr["time_lost_s"],
               "capture_gate_failures": d["gates"], "energy_status": "modelled (sim_battery.py)"}
        row.update(battery_window(b, t_lo, t_hi))
        row.update(span_stats(res, d["off"] + t_lo, d["off"] + t_hi))
        dout.append(row)
    with (D / "readings_drives.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(dout[0])); w.writeheader(); w.writerows(dout)
    print(f"readings: {len(out)} segments, {len(dout)} drives -> {D}/readings_*.csv")
    print(f"clock check (folder start - sim start), s: median {np.median(offsets):+.1f}, range "
          f"{offsets.min():+.1f} .. {offsets.max():+.1f}")


if __name__ == "__main__":
    main()
