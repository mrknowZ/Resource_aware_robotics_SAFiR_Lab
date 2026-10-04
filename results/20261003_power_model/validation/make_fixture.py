#!/usr/bin/env python3
"""FIXTURE GENERATOR — SYNTHETIC DATA ONLY (AGENTS.md rule 3). Never a result, never a stand-in for a capture.

  make_fixture.py --out DIR --variant physical|spin_artifact|no_terrain|controller_artifact [--seed 0]

Writes fake capture folders (FIXTURE_<name>_capture/Husky1/{control.txt,pose_world_frame.txt,power.txt,
power_info.json}, route.json, FIXTURE_README.txt) and DIR/manifest.jsonl, all stamped domain "fixture", so that
analyze_power_validation.py can be exercised end to end (it refuses them without --allow-fixture).

The capture list mirrors VALIDATION_PLAN.md section 5. The synthetic vehicle imitates the Chaos CPHusky AS DESCRIBED
in SIM_SIGNALS.md (source reading, not runtime-verified), with INVENTED numbers where that file is open:
  mass 500 kg; rear-wheel drive; wheel r 0.15 m; drive force = throttle^2 * F_MAX, cut to 0 at the 0.85 m/s governor;
  applied force capped by grip (3.4 kN); NO rolling resistance; small speed damping; surface dissipation as a force
  while moving (coarse > fine > smooth = 0, invented); steering costs no wheel power (yaw torque on the chassis).
  Physics step 5 ms; the energy counters are integrated once per FRAME (60 fps; 40 fps when fps_cap) from the latest
  physics state, like a game-thread accumulator; power.txt rows are sampled at 50 Hz.
--counter physics (default) integrates the counters every 5 ms step (ideal); --counter frame imitates a game-thread
accumulator (route C1 of SIM_SIGNALS.md) -> T7 should FAIL because it aliases the governor's on/off torque.
Variants (what the tests should say):
  physical            shaft power = applied force x v            -> core tests PASS, T3 PASS, T5 LIMIT_CONFIRMED
  spin_artifact       commanded torque x wheel speed incl. spin   -> T4a / T4b FAIL (throttle-dependent loss; the
                                                                     physics tests at the primary 0.15 pass: no spin there)
  no_terrain          surfaces dissipate nothing                  -> T3 FAIL, T4a FAIL (judged against a zero terrain
                                                                     effect); physics tests PASS
  controller_artifact P = k throttle(t - 3 s) v                   -> T1/T2/T3/T4a/T4b/T6 FAIL
"""
import argparse
import json
import math
from pathlib import Path

import numpy as np

M, R_W, G = 500.0, 0.15, 9.81
F_MAX, F_GRIP, V_GOV, B_V = 113800.0, 3400.0, 0.85, 20.0
D_SURF = {"bare": 0.0, "smooth": 0.0, "fine_gravel": 60.0, "coarse_rock": 150.0}
DT = 0.005


def plan():
    caps = [("parked01", {"test": "parked", "site": "D0", "controller": "fixed", "fixed_throttle": 0.0}, "parked", {})]
    for site, deg, n in (("C2", 6.5, 3), ("C1", 7.5, 3), ("C4", 4.6, 2)):
        for k in range(n):
            caps.append((f"slope_{site}_up{k + 1}", {"test": "slope", "site": site, "direction": "up",
                                                       "controller": "fixed", "fixed_throttle": 0.15},
                         "line", {"len": 16, "deg": deg, "thr": 0.15}))
    for k in range(2):
        caps.append((f"slope_C2_up_t60_{k + 1}", {"test": "slope", "site": "C2", "direction": "up",
                                                   "controller": "fixed", "fixed_throttle": 0.6},
                     "line", {"len": 16, "deg": 6.5, "thr": 0.6}))
    for thr in (0.15, 0.3, 0.6):
        for d in ("east", "west"):
            caps.append((f"flat_{int(thr * 100)}_{d}", {"test": "flat", "site": "D0", "direction": d, "controller": "fixed",
                                                        "fixed_throttle": thr},
                         "line", {"len": 31, "deg": 0.6 if d == "east" else -0.6, "thr": thr}))
    for d in ("east", "west"):
        caps.append((f"flat_pi_{d}", {"test": "flat", "site": "D0", "direction": d, "controller": "pi"},
                     "line", {"len": 31, "deg": 0.6 if d == "east" else -0.6}))
    for R in (3.0, 6.0):
        for d in ("cw", "ccw"):
            for k in range(2):
                caps.append((f"turn_R{R:g}_{d}{k + 1}", {"test": "turn", "site": "D0", "direction": d,
                                                          "controller": "fixed", "fixed_throttle": 0.15, "radius_m": R},
                             "circle", {"R": R, "thr": 0.15}))
    D = [(-286, "east"), (-288, "west"), (-290, "east"), (-292, "west"), (-294, "east"), (-287, "west")]
    groups = [("fx15", 0.15, D), ("fx30", 0.3, D[:4]), ("fx60", 0.6, D[:4]), ("pi", None, D[:4])]
    for tag, thr, lanes in groups:
        for i, (lane, d) in enumerate(lanes):
            rec = {"test": "terrain", "track": "D", "direction": d, "lane": lane,
                   "controller": "pi" if thr is None else "fixed"}
            if thr is not None:
                rec["fixed_throttle"] = thr
            caps.append((f"terrD_{tag}_{i + 1:02d}", rec, "track", {"track": "D", "dir": d, "thr": thr}))
    for i, (lane, d) in enumerate(D[:2]):
        caps.append((f"terrD_fps40_{i + 1:02d}", {"test": "terrain", "track": "D", "direction": d, "lane": lane,
                                                   "controller": "fixed", "fixed_throttle": 0.15, "fps_cap": 40},
                     "track", {"track": "D", "dir": d, "thr": 0.15, "fps": 40}))
    for i, (lane, d) in enumerate([(-81, "east"), (-83, "west"), (-85, "east"), (-87, "west"), (-89, "east"),
                                   (-82, "west")]):
        caps.append((f"terrC_fx15_{i + 1:02d}", {"test": "terrain", "track": "C", "direction": d, "lane": lane,
                                                  "controller": "fixed", "fixed_throttle": 0.15},
                     "track", {"track": "C", "dir": d, "thr": 0.15}))
    return caps


TRACKS = {  # along-track strips of an EAST drive: (surface, a0, a1, grade_deg)
    "D": [("coarse_rock", 1.5, 9.5, 0.6), ("smooth", 11.5, 19.5, 0.6), ("fine_gravel", 21.5, 29.5, 0.6)],
    "C": [("smooth", 1.5, 9.5, -1.3), ("coarse_rock", 11.5, 19.5, 5.9), ("fine_gravel", 21.5, 29.5, -1.6)],
}


def track_strips(p, L=31.0):
    st = TRACKS[p["track"]]
    if p["dir"] == "west":
        st = [(su, L - a1, L - a0, -g) for su, a0, a1, g in reversed(st)]
    return st


def geometry(kind, p):
    if kind == "line":
        th = math.radians(p["deg"])
        return p["len"], lambda s: (0.0, s, math.pi / 2, "bare", th)
    if kind == "circle":
        R = p["R"]
        return 3 * math.pi * R, lambda s: (R * math.cos(s / R), R * math.sin(s / R), s / R + math.pi / 2, "bare", 0.0)
    strips = track_strips(p)

    def f(s):
        su, gr = "bare", 0.0
        for name, a0, a1, g in strips:
            if a0 - 1.0 <= s <= a1 + 1.0:
                gr = g
            if a0 <= s <= a1:
                su = name
        return 0.0, s, math.pi / 2, su, math.radians(gr)
    return 31.0, f


def simulate(kind, p, variant, rng, counter="physics"):
    L, geo = geometry(kind, p) if kind != "parked" else (0.0, None)
    t, s, v, h, integ = 0.0, 0.0, 0.0, 0.0, 0.0
    frame_dt = 1.0 / p.get("fps", 60)
    next_frame, E_cum = 0.0, 0.0
    hist_t, hist_thr, out = [], [], []
    dur = 30.0 if kind == "parked" else L / 0.4 + 15
    while t < dur:
        if kind == "parked":
            P = rng.normal(0, 0.05)
            if t >= next_frame:
                E_cum += P * frame_dt; next_frame += frame_dt
            out.append((t, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, P, E_cum))
            t += DT; continue
        n, e, yaw, surf, th = geo(s)
        if p.get("thr") is not None:
            thr = p["thr"]
        else:                                             # PI as drive_straight_capture (target 0.9 > governor)
            err = 0.9 - v; integ = min(max(integ + err * DT, -2), 2)
            thr = min(max(0.55 * err + 0.3 * integ + 0.3, 0.02), 0.85)
        F_cmd = thr ** 2 * F_MAX
        slip = 0.0
        if variant == "spin_artifact" and F_cmd > F_GRIP:
            slip = min(0.3 * (F_cmd / F_GRIP - 1), 1.0)
        if v + slip >= V_GOV:
            F_cmd, slip = 0.0, 0.0                         # governor: torque cut at the rpm limit
        F_app = min(F_cmd, F_GRIP)
        surf_d = 0.0 if variant == "no_terrain" else D_SURF[surf]
        bump = rng.normal(0, 0.5 * surf_d) if surf_d else 0.0
        F_res = (B_V * v + surf_d + bump) if v > 1e-3 else 0.0
        a = (F_app - F_res - M * G * math.sin(th)) / M
        if v <= 1e-3 and F_app <= M * G * math.sin(th):
            a = 0.0
        v = max(0.0, v + a * DT); s += v * DT; h += v * math.sin(th) * DT
        hist_t.append(t); hist_thr.append(thr)
        if variant == "controller_artifact":
            j = int(np.searchsorted(hist_t, t - 3.0))
            F_sig = 1000.0 * (hist_thr[j] if t >= 3.0 else 0.85)
            tau, w = F_sig * R_W / 2, v / R_W
        elif variant == "spin_artifact":
            tau, w = F_cmd * R_W / 2, (v + slip) / R_W     # commanded torque x wheel speed incl. spin
        else:
            tau, w = F_app * R_W / 2, v / R_W
        P = 2 * tau * w
        if counter == "physics":                           # ideal: integrated every physics step
            E_cum += P * DT
        elif t >= next_frame:                              # game-thread accumulator: latest state x frame dt
            E_cum += P * frame_dt; next_frame += frame_dt
        out.append((t, s, n, e, yaw, h, v, thr, tau, P, E_cum, w))
        t += DT
        if s >= L:
            break
    return out


def write_capture(root, name, rec, kind, p, variant, rng, counter):
    d = root / f"FIXTURE_{name}_capture"; hd = d / "Husky1"; hd.mkdir(parents=True, exist_ok=True)
    sim = simulate(kind, p, variant, rng, counter)
    T0 = 5.7
    with open(hd / "control.txt", "w") as f:
        f.write("# t n e yaw_deg ref_n ref_e ref_yaw_deg v_ref speed throttle brake steering rpm xte new_collision\n")
        for x in sim[::10]:                                # 20 Hz
            t, s, n, e, yaw, h, v, thr = x[:8]
            f.write(f"{t + T0:.4f} {n:.4f} {e:.4f} {math.degrees(yaw):.3f} {n:.4f} {e:.4f} {math.degrees(yaw):.3f} "
                    f"0.900 {v + (rng.normal(0, 0.003) if v > 0 else 0.0):.4f} {thr:.4f} 0.0000 0.0 500.0 0.0 0\n")
    with open(hd / "pose_world_frame.txt", "w") as f:
        for x in sim[::40]:                                # 5 Hz
            t, s, n, e, yaw, h = x[:6]
            f.write(f"{t + T0:.6f} {n:.6f} {e:.6f} {-h + rng.normal(0, 0.002):.6f} {math.cos(yaw / 2):.6f} 0.0 0.0 "
                    f"{math.sin(yaw / 2):.6f}\n")
    with open(hd / "power.txt", "w") as f:
        f.write("# t tau_fl tau_fr tau_rl tau_rr w_fl w_fr w_rl w_rr E_fl E_fr E_rl E_rr P_mech\n")
        for x in sim[::4]:                                 # 50 Hz samples
            if len(x) == 11:
                t, tau, w, P, E = x[0], 0.0, 0.0, x[9], x[10]
            else:
                t, tau, w, P, E = x[0], x[8], x[11], x[9], x[10]
            f.write(f"{t + T0:.4f} 0 0 {tau:.4f} {tau:.4f} {w:.4f} {w:.4f} {w:.4f} {w:.4f} "
                    f"0 0 {E / 2:.4f} {E / 2:.4f} {(2 * tau * w if len(x) == 12 else P):.4f}\n")
    (hd / "power_info.json").write_text(json.dumps({
        "domain": "fixture", "mass_kg": M, "mass_source": "FIXTURE: invented by make_fixture.py",
        "wheel_radius_m": R_W, "wheel_inertia_kgm2": [], "reflected_inertia_kg": 0.0, "gravity_m_s2": G,
        "signal_source": f"FIXTURE variant {variant}, counters per {counter}", "rate_hz": 50}, indent=1))
    if kind == "track":
        (d / "route.json").write_text(json.dumps({"run": name, "note": "FIXTURE", "strips_crossed": [
            {"name": f"S{i + 1}", "surface": su, "along_track_m": [a0, a1]}
            for i, (su, a0, a1, g) in enumerate(track_strips(p))]}, indent=1))
    (d / "FIXTURE_README.txt").write_text("SYNTHETIC FIXTURE (make_fixture.py). Not a simulator capture. Not a result.\n")
    return d


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--variant", choices=["physical", "spin_artifact", "no_terrain", "controller_artifact"], required=True)
    ap.add_argument("--counter", choices=["physics", "frame"], default="physics",
                    help="energy counters integrated every physics step (ideal, plugin route C3) or once per frame from "
                         "the latest state (game-thread accumulator, route C1: aliases the governor's torque pulses)")
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()
    rng = np.random.default_rng(a.seed)
    a.out.mkdir(parents=True, exist_ok=True)
    lines = []
    for name, rec, kind, p in plan():
        d = write_capture(a.out, name, rec, kind, p, a.variant, rng, a.counter)
        lines.append(json.dumps({"capture": str(d.resolve()), **rec, "domain": "fixture"}))
    (a.out / "manifest.jsonl").write_text("\n".join(lines) + "\n")
    print(f"FIXTURE ({a.variant}, counters per {a.counter}): {len(lines)} synthetic captures -> {a.out}")


if __name__ == "__main__":
    main()
