#!/usr/bin/env python3
"""Convert a capture's Husky1/wheel_energy.txt into the validation interface Husky1/power.txt + power_info.json.

  wheel_energy_to_power.py CAPTURE_DIR [--force] [--mass-kg 500] [--wheel-order I_FL,I_FR,I_RL,I_RR]
  wheel_energy_to_power.py --self-test        (builds a FIXTURE capture in a temp folder, converts, loads it with
                                               analyze_power_validation.Capture; synthetic data, code test only)

SIMULATION ONLY. Never talks to the simulator. Input: wheel_energy.txt written by
scripts/drive_straight_capture.py --log-wheel-energy (plugin counters of HERCULES54 branch wheel-energy-counters,
results/20261003_power_model/IMPLEMENTATION.md). Output format: the docstring of analyze_power_validation.py.

What is converted, and how (nothing is invented):
  t                     same clock as control.txt (copied)
  tau_xx, w_xx          per-wheel drive torque (N m) and angular velocity (rad/s) at that tick (copied)
  E_xx                  per-wheel CUMULATIVE shaft energy = plugin counter energy_shaft_wheel_j, rebased to 0 at the
                        first row ("zero at logger start"); integrated in the plugin every game tick
  P_mech                sum_i tau_i * w_i at that tick (instantaneous sample)
  E_brake, brake_xx     energy_brake_j rebased (COMMANDED brake torque x |w|, not dissipation) and per-wheel brake torque
  E_trac_est            energy_trac_est_j rebased (plugin ESTIMATE)
  P_trac_est            the same estimate formula evaluated on this tick's per-wheel values
  load_xx, slip_xx, contact_xx, fps (= d energy_ticks / dt), counter_time_s, clamped_ticks (screening columns)
Wheel names: from the plugin's wheel resting positions (wheel_pos_x + = forward, wheel_pos_y + = RIGHT, Unreal
left-handed frame), cross-checked against the Chaos axle type when it is defined. If positions are missing, the
conversion refuses unless --wheel-order names the indices explicitly (then recorded as the mapping source).
Domain: "fixture" if metadata.json says so or the log header says FIXTURE; "sim" only if metadata.json carries the
capture client's wheel_energy_log record; otherwise refused.
"""
import argparse
import json
import math
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

WHEELS = ["fl", "fr", "rl", "rr"]
# Runtime values read with route B (console GetAll, 2026-10-04 05:42 UTC): results/20261003_power_model/routeB_getall_raw.txt
MASS_KG_RUNTIME = 500.0
MAX_RPM, GEAR, FINAL = 500.0, 3.0, 3.08
GRAVITY = 9.80   # Blocks/Config/DefaultEngine.ini DefaultGravityZ=-980 cm/s^2 (config value, not runtime-read)


def read_wheel_energy(path):
    """Columns from the '# t ...' header line (the first comment line is prose)."""
    cols = None
    with open(path) as f:
        head = []
        for line in f:
            if not line.startswith("#"):
                break
            head.append(line)
    for line in head:
        parts = line.lstrip("#").split()
        if parts and parts[0] == "t":
            cols = parts
    if cols is None:
        raise ValueError(f"{path}: no '# t ...' column header")
    data = np.loadtxt(path, comments="#", ndmin=2)
    if data.shape[0] < 2:
        raise ValueError(f"{path}: fewer than 2 rows")
    if data.shape[1] != len(cols):
        raise ValueError(f"{path}: {data.shape[1]} columns but the header names {len(cols)}")
    return {c: data[:, i] for i, c in enumerate(cols)}, "".join(head)


def wheel_map(d, n, order_arg):
    """index of fl, fr, rl, rr; and how it was established."""
    if order_arg:
        idx = [int(x) for x in order_arg.split(",")]
        if sorted(idx) != list(range(n)):
            raise ValueError(f"--wheel-order must be a permutation of 0..{n - 1}")
        return dict(zip(WHEELS, idx)), f"--wheel-order {order_arg} (given by the operator)"
    x = np.array([np.median(d[f"wheel_pos_x_{i}"]) for i in range(n)])
    y = np.array([np.median(d[f"wheel_pos_y_{i}"]) for i in range(n)])
    for i in range(n):
        if np.ptp(d[f"wheel_pos_x_{i}"]) > 1e-3 or np.ptp(d[f"wheel_pos_y_{i}"]) > 1e-3:
            raise ValueError(f"wheel {i} resting position changes during the capture")
    order_x = np.argsort(-x)                     # forward first
    front, rear = order_x[:2], order_x[2:]
    if not (x[front].min() - x[rear].max() > 0.05):
        raise ValueError(f"wheel positions do not separate front/rear (x = {x.round(3).tolist()}); give --wheel-order")
    m = {}
    for axle, pair in (("f", front), ("r", rear)):
        a, b = pair
        if abs(y[a] - y[b]) < 0.05:
            raise ValueError(f"wheel positions do not separate left/right (y = {y.round(3).tolist()}); give --wheel-order")
        left, right = (a, b) if y[a] < y[b] else (b, a)     # + y = RIGHT in the Unreal frame
        m[axle + "l"], m[axle + "r"] = int(left), int(right)
    axles = [int(np.median(d[f"wheel_axle_{i}"])) for i in range(n)]
    note = "wheel_pos_x/y (plugin resting positions; +x forward, +y right)"
    if all(a in (1, 2) for a in axles):
        for w in WHEELS:
            want = 1 if w[0] == "f" else 2
            if axles[m[w]] != want:
                raise ValueError(f"position says {w} = wheel {m[w]} but its Chaos axle type is {axles[m[w]]}")
        note += "; consistent with the Chaos axle types"
    else:
        note += f"; axle types not all defined ({axles}), not cross-checked"
    return {w: m[w] for w in WHEELS}, note


def convert(cap, force=False, mass_kg=MASS_KG_RUNTIME, order_arg=None):
    cap = Path(cap)
    h = cap / "Husky1"
    src = h / "wheel_energy.txt"
    out_p, out_i = h / "power.txt", h / "power_info.json"
    if (out_p.exists() or out_i.exists()) and not force:
        raise SystemExit(f"{out_p} / {out_i} exist; --force to overwrite")
    meta = json.loads((cap / "metadata.json").read_text()) if (cap / "metadata.json").exists() else {}
    d, head = read_wheel_energy(src)
    wel = meta.get("wheel_energy_log") or {}
    if meta.get("domain") == "fixture" or "FIXTURE" in head:
        domain = "fixture"
    elif wel:
        domain = "sim"
    else:
        raise SystemExit(f"{cap}: no metadata.json wheel_energy_log record and not marked fixture -- refusing to label it")
    if wel.get("aborted"):
        raise SystemExit(f"{cap}: the wheel-energy log was aborted during the capture ({wel.get('error')}); not converted")
    n = len([c for c in d if c.startswith("wheel_drive_torque_")])
    if n != 4:
        raise SystemExit(f"{src}: {n} wheels; the validation interface needs exactly 4")
    t = d["t"]
    if np.any(np.diff(t) <= 0):
        raise SystemExit(f"{src}: time stamps not strictly increasing")
    if np.any(np.diff(d["energy_ticks"]) < 0):
        raise SystemExit(f"{src}: energy_ticks decreases (vehicle reset during the capture); counters not usable")
    m, map_note = wheel_map(d, n, order_arg)

    def rebased(k):
        return d[k] - d[k][0]

    # per-wheel counters must add up to the plugin's total (same integration in the plugin)
    e_sum = sum(rebased(f"energy_shaft_wheel_j_{i}") for i in range(n))
    e_tot = rebased("energy_shaft_j")
    if np.max(np.abs(e_sum - e_tot)) > 1e-6 * max(1.0, np.max(np.abs(e_tot))):
        raise SystemExit(f"{src}: per-wheel shaft energies do not add up to energy_shaft_j")

    cols, out = ["t"], [t]
    for pre, k in (("tau", "wheel_drive_torque"), ("w", "wheel_omega")):
        for w in WHEELS:
            cols.append(f"{pre}_{w}"); out.append(d[f"{k}_{m[w]}"])
    for w in WHEELS:
        cols.append(f"E_{w}"); out.append(rebased(f"energy_shaft_wheel_j_{m[w]}"))
    cols.append("P_mech"); out.append(sum(d[f"wheel_drive_torque_{i}"] * d[f"wheel_omega_{i}"] for i in range(n)))
    cols.append("E_brake"); out.append(rebased("energy_brake_j"))
    for w in WHEELS:
        cols.append(f"brake_{w}"); out.append(d[f"wheel_brake_torque_{m[w]}"])
    cols.append("E_trac_est"); out.append(rebased("energy_trac_est_j"))
    p_trac = np.zeros_like(t)
    for i in range(n):          # the plugin's formula (IMPLEMENTATION.md section 4), on this tick's values
        tau, tb, om = d[f"wheel_drive_torque_{i}"], d[f"wheel_brake_torque_{i}"], d[f"wheel_omega_{i}"]
        re, load = d[f"wheel_radius_{i}"], d[f"wheel_load_{i}"]
        grip = d[f"wheel_friction_{i}"] * load * d[f"wheel_friction_mult_{i}"]
        ok = (d[f"wheel_contact_{i}"] > 0) & ~(tb > np.abs(tau)) & (re > 1e-6) & (load > 0) & (tau != 0)
        f = np.minimum(np.abs(tau) / np.where(re > 1e-6, re, 1.0), grip)
        p_trac += np.where(ok, np.sign(tau) * f * om * re, 0.0)
    cols.append("P_trac_est"); out.append(p_trac)
    # per-physics-substep counters (plugin branch substep-energy): cumulative per wheel, and power as their time derivative
    if f"energy_ss_shaft_wheel_j_0" in d and np.all(d.get("energy_ss_available", np.zeros(1)) == 1):
        if np.any(np.diff(d["energy_ss_substeps"]) < 0):
            raise SystemExit(f"{src}: energy_ss_substeps decreases (physics vehicle recreated); substep counters not usable")
        for pre, k, pc in (("Ess", "energy_ss_shaft_wheel_j", "P_shaft_ss"), ("Etr", "energy_ss_trac_wheel_j", "P_trac_ss")):
            tot = np.zeros_like(t)
            for w in WHEELS:
                e = rebased(f"{k}_{m[w]}"); cols.append(f"{pre}_{w}"); out.append(e); tot = tot + e
            p = np.r_[np.nan, np.diff(tot) / np.diff(t)]
            p[0] = p[1] if len(p) > 1 else 0.0
            cols.append(pc); out.append(p)
        cols.append("ss_substeps"); out.append(rebased("energy_ss_substeps"))
    for pre, k in (("load", "wheel_load"), ("slip", "wheel_slip"), ("contact", "wheel_contact")):
        for w in WHEELS:
            cols.append(f"{pre}_{w}"); out.append(d[f"{k}_{m[w]}"])
    fps = np.r_[np.nan, np.diff(d["energy_ticks"]) / np.diff(t)]
    cols += ["fps", "counter_time_s", "clamped_ticks"]
    out += [fps, rebased("energy_time_s"), rebased("energy_clamped_ticks")]

    table = np.column_stack(out)
    with open(out_p, "w") as f:
        f.write("# " + " ".join(cols) + "\n")
        np.savetxt(f, table, fmt="%.10g")

    radii = np.concatenate([d[f"wheel_radius_{i}"] for i in range(n)])
    r = float(np.median(radii))
    span = float(t[-1] - t[0])
    info = {
        "domain": domain,
        "mass_kg": mass_kg,
        "mass_source": ("runtime console GetAll ChaosWheeledVehicleMovementComponent Mass = 500 "
                        "(results/20261003_power_model/routeB_getall_raw.txt, 2026-10-04)"
                        if mass_kg == MASS_KG_RUNTIME else "given with --mass-kg"),
        "wheel_radius_m": r,
        "wheel_radius_spread_m": float(np.ptp(radii)),
        "governor_speed_m_s": MAX_RPM / (GEAR * FINAL) * 2 * math.pi / 60 * r,
        "governor_source": "MaxRPM 500 / (gear 3.0 x final 3.08) x radius; runtime GetAll values (routeB_getall_raw.txt)",
        "wheel_inertia_kgm2": [],
        "wheel_inertia_note": ("Chaos resets omega to ground speed / Re + slip every step (WheelSystem.cpp:219-222); "
                               "no wheel spin-up energy is stored, so no wheel inertia term"),
        "reflected_inertia_kg": 0.0,
        "gravity_m_s2": GRAVITY,
        "gravity_source": "Blocks/Config/DefaultEngine.ini DefaultGravityZ=-980 (config, not runtime-read)",
        "signal_source": ("plugin wheel-energy counters via getCarState (HERCULES54 branch wheel-energy-counters), "
                          "logged by drive_straight_capture.py --log-wheel-energy, converted by "
                          "results/20261003_power_model/validation/wheel_energy_to_power.py"),
        "rate_hz": float(1.0 / np.median(np.diff(t))),
        "wheel_map": m,
        "wheel_map_source": map_note,
        "counter_screen": {
            "clamped_ticks": int(d["energy_clamped_ticks"][-1] - d["energy_clamped_ticks"][0]),
            "max_raw_dt_s": float(np.max(d["energy_max_dt_s"])),
            "counter_time_over_clock": float((d["energy_time_s"][-1] - d["energy_time_s"][0]) / span) if span > 0 else None,
            "ticks": int(d["energy_ticks"][-1] - d["energy_ticks"][0]),
        },
        "plugin_build": wel.get("plugin_build"),
        "speed_control": meta.get("speed_control"), "fixed_throttle": meta.get("fixed_throttle"),
        "converted_from": "Husky1/wheel_energy.txt",
        "converted_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "note": ("simulated Chaos wheel quantities, not measured electrical power; energy_brake = commanded brake "
                 "torque x |w|; E_trac_est / P_trac_est are estimates"),
    }
    out_i.write_text(json.dumps(info, indent=1) + "\n")
    return out_p, out_i, info


# ------------------------------------------------------------------------------------------------ self-test (FIXTURE)
def _write_fixture(cap, order=(2, 0, 3, 1), reset_at=None, zero_pos=False):
    """SYNTHETIC FIXTURE capture (labelled domain 'fixture' + FIXTURE header). Chaos wheel index order is scrambled on
    purpose (order = indices of fl, fr, rl, rr; default: index 0 = FR, 1 = RR, 2 = FL, 3 = RL) to test the mapping."""
    h = cap / "Husky1"
    h.mkdir(parents=True)
    dt_tick, t_end, log_every = 1 / 60, 6.0, 3            # 60 fps counter, rows at 20 Hz
    pos = {"fl": (0.25, -0.28, 1), "fr": (0.25, 0.28, 1), "rl": (-0.25, -0.28, 2), "rr": (-0.25, 0.28, 2)}
    names = ["", "", "", ""]
    for w, idx in zip(WHEELS, order):
        names[idx] = w
    E = np.zeros(4); Eb = Et = T = 0.0; ticks = 0
    rows, ctl, pose = [], [], []
    k = 0
    for step in range(int(t_end / dt_tick)):
        tt = step * dt_tick
        v = min(0.85, 0.5 * tt)
        om = v / 0.15
        tau = np.array([120.0 if names[i][0] == "r" else 0.0 for i in range(4)]) * (1 + 0.1 * math.sin(3 * tt))
        omg = np.full(4, om)
        E += tau * omg * dt_tick; Eb += 0.0; Et += float(np.sum(tau * omg)) * dt_tick; T += dt_tick; ticks += 1
        if reset_at is not None and abs(tt - reset_at) < dt_tick / 2:
            ticks = 0
        if step % log_every == 0:
            px = [pos[names[i]][0] for i in range(4)] if not zero_pos else [0.0] * 4
            py = [pos[names[i]][1] for i in range(4)] if not zero_pos else [0.0] * 4
            ax = [pos[names[i]][2] for i in range(4)]
            vals = [tt, ticks, 0, dt_tick, T, float(E.sum()), Eb, Et]
            vals += list(tau) + [0.0] * 4 + list(omg) + [0.15] * 4 + [1226.0] * 4 + [0.0] * 4 + [0.7] * 4 + [2.0] * 4
            vals += [0] * 4 + [1] * 4 + ax + px + py + list(E)
            rows.append(vals)
            s = 0.5 * 0.25 * tt * tt if tt < 1.7 else 0.36125 + 0.85 * (tt - 1.7)
            ctl.append([tt, s, 0, 0, s, 0, 0, 0.85, v, 0.3, 0, 0, 500, 0, 0])
            pose.append([tt, s, 0, 0, 1, 0, 0, 0])
            k += 1
    arrays = ["wheel_drive_torque", "wheel_brake_torque", "wheel_omega", "wheel_radius", "wheel_load", "wheel_slip",
              "wheel_friction", "wheel_friction_mult", "wheel_slipping", "wheel_contact", "wheel_axle", "wheel_pos_x",
              "wheel_pos_y", "energy_shaft_wheel_j"]
    cols = ["t", "energy_ticks", "energy_clamped_ticks", "energy_max_dt_s", "energy_time_s", "energy_shaft_j",
            "energy_brake_j", "energy_trac_est_j"] + [f"{a}_{i}" for a in arrays for i in range(4)]
    with open(h / "wheel_energy.txt", "w") as f:
        f.write("# FIXTURE -- SYNTHETIC wheel-energy log written by wheel_energy_to_power.py --self-test, not a capture\n")
        f.write("# " + " ".join(cols) + "\n")
        np.savetxt(f, np.array(rows), fmt="%.12g")
    np.savetxt(h / "control.txt", np.array(ctl), fmt="%.6f", header="t n e yaw_deg ref_n ref_e ref_yaw_deg v_ref speed "
               "throttle brake steering rpm xte new_collision")
    np.savetxt(h / "pose_world_frame.txt", np.array(pose), fmt="%.6f")
    (cap / "metadata.json").write_text(json.dumps({"domain": "fixture", "speed_control": "fixed_throttle",
                                                   "fixed_throttle": 0.3,
                                                   "wheel_energy_log": {"file": "Husky1/wheel_energy.txt",
                                                                        "aborted": False, "error": None}}))
    (cap / "FIXTURE_README.txt").write_text("SYNTHETIC FIXTURE for wheel_energy_to_power.py --self-test. Not data.\n")
    return E, Et


def self_test():
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import analyze_power_validation as apv
    ok = True
    with tempfile.TemporaryDirectory(prefix="FIXTURE_wheel_energy_") as td:
        cap = Path(td) / "FIXTURE_wheel_energy_capture"
        E_true, Et_true = _write_fixture(cap)
        p, i, info = convert(cap)
        c = apv.Capture({"capture": str(cap), "test": "flat", "domain": "fixture"}, "P_mech")
        t0, t1 = float(c.t[0]), float(c.t[-1])
        e_val = c.energy(t0, t1)
        pw = apv.read_table(p)
        e_counter = float(sum(pw[f"E_{w}"][-1] for w in WHEELS))
        rl_last, fl_last = float(pw["E_rl"][-1]), float(pw["E_fl"][-1])
        checks = {
            "domain fixture": info["domain"] == "fixture",
            "map from positions (scrambled order 2,0,3,1)": info["wheel_map"] == {"fl": 2, "fr": 0, "rl": 3, "rr": 1},
            "front wheels carry no shaft energy (RWD fixture)": abs(fl_last) < 1e-9 and rl_last > 0,
            "analyzer loads power.txt; columns present": all(k in c.pw for k in apv.REQUIRED),
            "analyzer integrates from the plugin counters (Ecum), = counter sum": c.Ecum is not None
                and abs(e_val - e_counter) < 1e-6 * max(1.0, e_counter),
            "radius / governor": abs(info["wheel_radius_m"] - 0.15) < 1e-9 and abs(info["governor_speed_m_s"] - 0.850) < 0.001,
        }
        print(f"  Capture.energy over the log = {e_val:.3f} J (rebased plugin counter sum at the last row = "
              f"{e_counter:.3f} J)")
        for k, v in checks.items():
            print(f"  {'OK  ' if v else 'FAIL'} {k}")
            ok &= bool(v)
        for label, kw, want in (("reset during capture", {"reset_at": 3.0}, "energy_ticks decreases"),
                                ("missing positions", {"zero_pos": True}, "do not separate")):
            cap2 = Path(td) / f"FIXTURE_{label.replace(' ', '_')}_capture"
            _write_fixture(cap2, **kw)
            try:
                convert(cap2)
                print(f"  FAIL {label}: was accepted"); ok = False
            except (SystemExit, ValueError) as exc:
                hit = want in str(exc)
                print(f"  {'OK  ' if hit else 'FAIL'} {label} refused: {exc}"); ok &= hit
    print("SELF-TEST (FIXTURE, synthetic):", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("capture", nargs="?", type=Path)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--mass-kg", type=float, default=MASS_KG_RUNTIME)
    ap.add_argument("--wheel-order", default=None, help="indices of fl,fr,rl,rr (only if positions are unavailable)")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    if a.capture is None:
        ap.error("give a capture folder or --self-test")
    p, i, info = convert(a.capture, a.force, a.mass_kg, a.wheel_order)
    print(f"{p}\n{i}\ndomain={info['domain']} map={info['wheel_map']} ({info['wheel_map_source']}) "
          f"screen={info['counter_screen']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
