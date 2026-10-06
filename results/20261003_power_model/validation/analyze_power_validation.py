#!/usr/bin/env python3
"""Pre-registered physics validation of a SIMULATED Husky power signal (results/20261003_power_model/VALIDATION_PLAN.md).

  analyze_power_validation.py --manifest MANIFEST.jsonl [...] --out DIR [--allow-fixture] [--signal P_mech]
        [--n-boot 5000] [--seed 0] [--window-m 1.5] [--prior-s 5] [--primary-throttle 0.15]

SIMULATION ONLY. Never talks to the simulator. Reads captures listed in a manifest (JSON lines, written by the wrappers):
  {"capture": "experiments/<stamp>_<tag>_capture", "test": "parked|slope|flat|turn|terrain",
   "site": "C2", "direction": "up|down|east|west|cw|ccw", "controller": "fixed|pi|brake", "fixed_throttle": 0.3,
   "radius_m": 3.0, "track": "D", "lane": -286, "fps_cap": 40, "domain": "sim|fixture"}

INPUT INTERFACE (per capture folder; the stage-2 power logger must produce exactly this):
  Husky1/control.txt          existing (drive_straight_capture.py): t n e yaw_deg ref_n ref_e ref_yaw_deg v_ref speed
                              throttle brake steering rpm xte new_collision
  Husky1/pose_world_frame.txt existing: t n e d qw qx qy qz (session NED)
  Husky1/power.txt            NEW. Whitespace table; first line '#' header naming the columns. One row per log tick.
     REQUIRED  t                          s, same clock/origin as control.txt (the capture's t0_ns)
               tau_fl tau_fr tau_rl tau_rr N m, Chaos per-wheel DriveTorque at that tick (+ = forward; brake excluded)
               w_fl w_fr w_rl w_rr        rad/s, wheel angular velocity at that tick (+ = forward rolling)
               E_fl E_fr E_rl E_rr        J, CUMULATIVE per-wheel shaft energy integral(tau*w dt), integrated in the
                                          plugin EVERY TICK (not from these samples), zero at logger start
               P_mech                     W, sum_i tau_i*w_i at that tick (instantaneous sample; aliases the governor)
     OPTIONAL  E_brake                    J, cumulative integral(sum brake_i*|w_i| dt) (else derived from brake_*)
               brake_fl..brake_rr         N m, brake torque magnitude
               E_trac_est, P_trac_est     J / W, traction estimate integral(sum min(|tau|/Re, mu N 2) w Re dt)
               E_elec, P_elec             J / W, electrical model of ELECTRICAL_MODEL.md (Mp_elec_model)
               tau_yaw_ctrl, wz           N m, rad/s: Chaos TorqueControl yaw torque on the chassis and yaw rate
               load_fl.., slip_fl.., contact_fl.., engine_rpm, gear, fps
  Husky1/power_info.json      NEW: {"domain": "sim"|"fixture", "mass_kg": m (RUNTIME value, e.g. GetAll ... Mass),
                              "governor_speed_m_s": MaxRPM / (gear x final) x r from runtime values (optional),
                              "mass_source": "...", "wheel_radius_m": r, "wheel_inertia_kgm2": [..4] or [] (Chaos resets
                              w to ground speed each step -> state why), "reflected_inertia_kg": 0, "gravity_m_s2": g,
                              "signal_source": "...", "rate_hz": nominal}
  route.json                  for terrain captures (tt_capture_run.py): strips_crossed[].along_track_m

Energy over an interval is taken from the cumulative counters (difference, interpolated at the ends) whenever the
signal has them (P_mech -> E_fl..E_rr, P_trac_est -> E_trac_est, P_elec -> E_elec); otherwise from the samples.
Fixture captures are refused unless --allow-fixture; outputs are then stamped FIXTURE (AGENTS.md rule 3).
Outputs: DIR/validation_report.json, DIR/VALIDATION_REPORT.md.
"""
import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]

# ---- pre-registered (VALIDATION_PLAN.md section 4). Do not edit without amending the plan first. ----
PRIMARY_THROTTLE = 0.15   # default; an amended value (plan section 6 rule) is passed with --primary-throttle
REPLICATION_SITES = ("C2", "C1")
THRESHOLDS = {
    "gate_rate_hz": 20.0, "gate_max_gap_s": 0.25, "gate_coverage": 0.95,
    "gate_pmech_rel": 0.01, "gate_pmech_abs_w": 0.5, "gate_speed_ratio": (0.90, 1.10),
    "t0_mean_abs": (1.0, 0.02), "t0_p95_abs": (2.0, 0.05), "t0_counter_drift_j_per_s": 1.0,
    "t1_mass_ratio_tol": 0.15, "t1_ci_band": (0.70, 1.30), "t1_site_tol": 0.20, "t1_speed_window": 0.20,
    "t2_ratio_band": (0.80, 1.25), "t2_each_band": (0.60, 1.60), "t2_min_dv2": 0.16,
    "t3_negligible_grade": 0.005,
    "t4a_rel_tol": 0.25, "t4a_ci_band": 0.50, "t4a_slope_tol": 0.10,
    "t5_negligible_grade": 0.005,
    "t6_tol_frac": 0.05, "t6_share": 0.95, "t6_hard_mult": 3.0, "t6_crr_band": (-0.005, 0.5),
    "t7_rel_tol": 0.10,
}
REQUIRED = ["t", "tau_fl", "tau_fr", "tau_rl", "tau_rr", "w_fl", "w_fr", "w_rl", "w_rr",
            "E_fl", "E_fr", "E_rl", "E_rr", "P_mech"]
WHEELS = ["fl", "fr", "rl", "rr"]
COUNTERS = {"P_mech": ["E_fl", "E_fr", "E_rl", "E_rr"], "P_trac_est": ["E_trac_est"], "P_elec": ["E_elec"],
            # per-physics-substep counters (plugin branch substep-energy; plan amendment 2026-10-06 12:30 UTC)
            "P_shaft_ss": ["Ess_fl", "Ess_fr", "Ess_rl", "Ess_rr"], "P_trac_ss": ["Etr_fl", "Etr_fr", "Etr_rl", "Etr_rr"]}


def read_table(path):
    with open(path) as f:
        head = f.readline()
    if not head.startswith("#"):
        raise ValueError(f"{path}: first line must be a '#' header naming the columns")
    cols = head.lstrip("#").split()
    data = np.loadtxt(path, comments="#", ndmin=2)
    if data.shape[1] != len(cols):
        raise ValueError(f"{path}: {data.shape[1]} columns but header names {len(cols)}")
    return {c: data[:, i] for i, c in enumerate(cols)}


def r3(x):
    if x is None:
        return None
    try:
        x = float(x)
    except (TypeError, ValueError):
        return x
    return round(x, 4) if math.isfinite(x) else None


class Capture:
    def __init__(self, rec, signal):
        self.rec = rec
        self.dir = Path(rec["capture"]) if Path(rec["capture"]).is_absolute() else REPO / rec["capture"]
        self.name = self.dir.name
        h = self.dir / "Husky1"
        ctl = np.loadtxt(h / "control.txt", comments="#", ndmin=2)
        self.ctl = {k: ctl[:, i] for i, k in enumerate(
            "t n e yaw ref_n ref_e ref_yaw v_ref speed throttle brake steering rpm xte new_collision".split())}
        pose = np.loadtxt(h / "pose_world_frame.txt", ndmin=2)
        self.pose = {"t": pose[:, 0], "n": pose[:, 1], "e": pose[:, 2], "d": pose[:, 3]}
        self.pw = read_table(h / "power.txt")
        self.info = json.loads((h / "power_info.json").read_text())
        rp = self.dir / "route.json"
        self.route = json.loads(rp.read_text()) if rp.exists() else {}
        missing = [c for c in REQUIRED if c not in self.pw]
        if missing:
            raise ValueError(f"power.txt lacks required columns {missing}")
        if signal not in self.pw:
            raise ValueError(f"power.txt has no column {signal!r}")
        self.signal = signal
        self.m = float(self.info["mass_kg"])
        self.g = float(self.info.get("gravity_m_s2", 9.81))
        r = float(self.info["wheel_radius_m"])
        J = self.info.get("wheel_inertia_kgm2")
        self.m_eff_known = J is not None
        self.m_eff = self.m + (sum(J) / r ** 2 if J else 0.0) + float(self.info.get("reflected_inertia_kg", 0.0))
        self.t = self.pw["t"]
        self.P = self.pw[signal]
        cc = [k for k in COUNTERS.get(signal, []) if k in self.pw]
        self.Ecum = sum(self.pw[k] for k in cc) if cc and len(cc) == len(COUNTERS[signal]) else None
        if "E_brake" in self.pw:
            self.Ebcum = self.pw["E_brake"]
        elif all(f"brake_{w}" in self.pw for w in WHEELS):
            pb = sum(np.abs(self.pw[f"brake_{w}"]) * np.abs(self.pw[f"w_{w}"]) for w in WHEELS)
            self.Ebcum = np.r_[0.0, np.cumsum(0.5 * (pb[1:] + pb[:-1]) * np.diff(self.t))]
        else:
            self.Ebcum = None
        ct = self.ctl["t"]
        step = np.hypot(np.diff(self.ctl["n"]), np.diff(self.ctl["e"])); step[step < 1e-4] = 0.0
        self.s = np.interp(self.t, ct, np.r_[0.0, np.cumsum(step)])
        self.v = np.interp(self.t, ct, self.ctl["speed"])
        self.h = np.interp(self.t, self.pose["t"], -self.pose["d"])
        self.yaw = np.interp(self.t, ct, np.unwrap(np.radians(self.ctl["yaw"])))

    def energy(self, t0, t1):
        if self.Ecum is not None:
            return float(np.interp(t1, self.t, self.Ecum) - np.interp(t0, self.t, self.Ecum))
        m = (self.t > t0) & (self.t < t1)
        tt = np.r_[t0, self.t[m], t1]
        pp = np.r_[np.interp(t0, self.t, self.P), self.P[m], np.interp(t1, self.t, self.P)]
        return float(np.sum(0.5 * (pp[1:] + pp[:-1]) * np.diff(tt)))

    def seg(self, t0, t1):
        E = self.energy(t0, t1)
        Eb = float(np.interp(t1, self.t, self.Ebcum) - np.interp(t0, self.t, self.Ebcum)) if self.Ebcum is not None else 0.0
        v0, v1 = self.v_at(t0), self.v_at(t1)
        h0, h1 = float(np.interp(t0, self.t, self.h)), float(np.interp(t1, self.t, self.h))
        dist = float(np.interp(t1, self.t, self.s) - np.interp(t0, self.t, self.s))
        dKE = 0.5 * self.m_eff * (v1 ** 2 - v0 ** 2)
        dPE = self.m * self.g * (h1 - h0)
        D = E - dKE - dPE
        return {"t0": t0, "t1": t1, "E_in": E, "E_brake": Eb, "dKE": dKE, "dPE": dPE, "D": D, "dist": dist,
                "vbar": dist / (t1 - t0) if t1 > t0 else float("nan"), "v0": v0, "v1": v1, "dh": h1 - h0,
                "grade": (h1 - h0) / dist if dist > 0 else float("nan"),
                "F_res": (D - Eb) / dist if dist > 0.5 else float("nan"),
                "P_mean": E / (t1 - t0) if t1 > t0 else float("nan"),
                "epm": E / dist if dist > 0.5 else float("nan")}

    def v_at(self, t, half=0.25):
        m = np.abs(self.t - t) <= half
        return float(np.median(self.v[m])) if m.any() else float(np.interp(t, self.t, self.v))

    def t_at_s(self, s):
        i = int(np.searchsorted(self.s, s))
        if i <= 0:
            return float(self.t[0])
        if i >= len(self.s):
            return float(self.t[-1])
        s0, s1 = self.s[i - 1], self.s[i]
        return float(self.t[i - 1] + (s - s0) / (s1 - s0) * (self.t[i] - self.t[i - 1])) if s1 > s0 else float(self.t[i])

    def accel_phase(self):
        """(t_start, t_end, v_ss): from 0.2 s before first motion to 0.5 s after reaching 0.95 v_ss."""
        mv = np.nonzero(self.v > 0.05)[0]
        if not len(mv):
            return None
        i0 = mv[0]
        half = self.t >= self.t[i0] + 0.5 * (self.t[-1] - self.t[i0])
        v_ss = float(np.median(self.v[half]))
        reach = np.nonzero((self.v >= 0.95 * v_ss) & (np.arange(len(self.v)) > i0))[0]
        if not len(reach):
            return None
        return float(self.t[i0] - 0.2), float(self.t[reach[0]] + 0.5), v_ss

    def steady(self, start_m=2.0, end_margin_m=1.0):
        ph = self.accel_phase()
        s0 = start_m
        if ph:
            s0 = max(s0, float(np.interp(ph[1], self.t, self.s)) + 0.5)
        s1 = float(self.s[-1]) - end_margin_m
        return (self.t_at_s(s0), self.t_at_s(s1)) if s1 - s0 > 2.0 else None


# ------------------------------------------------------------------------------------------------ gates
def gates(c):
    T = THRESHOLDS
    out, fails = {}, []
    rec = sum(c.pw[f"tau_{w}"] * c.pw[f"w_{w}"] for w in WHEELS)
    ok = np.abs(c.pw["P_mech"] - rec) <= np.maximum(T["gate_pmech_rel"] * np.abs(rec), T["gate_pmech_abs_w"])
    out["pmech_consistent_share"] = float(ok.mean())
    if ok.mean() < 0.99:
        fails.append(f"P_mech != sum(tau*w) on {100 * (1 - ok.mean()):.1f} % of rows")
    vals = np.stack([c.pw[k] for k in REQUIRED[1:13]], 1)
    changed = np.r_[True, np.any(np.diff(vals, axis=0) != 0, axis=1)]
    dur = float(c.t[-1] - c.t[0]) if len(c.t) > 1 else 0.0
    out["genuine_rate_hz"] = float(changed.sum() / dur) if dur > 0 else 0.0
    if out["genuine_rate_hz"] < T["gate_rate_hz"]:
        fails.append(f"genuine power rate {out['genuine_rate_hz']:.1f}/s < {T['gate_rate_hz']}")
    moving = c.v > 0.05
    gaps = np.diff(c.t)
    gm = gaps[moving[1:]] if moving[1:].any() else gaps
    out["max_gap_s"] = float(gm.max()) if len(gm) else float("nan")
    if not out["max_gap_s"] <= T["gate_max_gap_s"]:
        fails.append(f"power gap {out['max_gap_s']:.2f} s")
    ct = c.ctl["t"]
    cov = (min(c.t[-1], ct[-1]) - max(c.t[0], ct[0])) / (ct[-1] - ct[0]) if ct[-1] > ct[0] else 0.0
    out["coverage"] = float(cov)
    if cov < T["gate_coverage"]:
        fails.append(f"power log covers {100 * cov:.0f} % of the drive")
    pt, pn, pe = c.pose["t"], c.pose["n"], c.pose["e"]
    if len(pt) > 6:
        k = 5
        gs = np.hypot(pn[k:] - pn[:-k], pe[k:] - pe[:-k]) / (pt[k:] - pt[:-k])
        rv = np.interp(0.5 * (pt[k:] + pt[:-k]), ct, c.ctl["speed"])
        mv = rv > 0.3
        out["pose_speed_ratio"] = float(np.median(gs[mv] / rv[mv])) if mv.sum() > 5 else float("nan")
        lo, hi = T["gate_speed_ratio"]
        if mv.sum() > 5 and not lo <= out["pose_speed_ratio"] <= hi:
            fails.append(f"pose/reported speed {out['pose_speed_ratio']:.2f}")
    if not (math.isfinite(c.m) and c.m > 0 and c.info.get("mass_source")):
        fails.append("mass_kg / mass_source missing in power_info.json")
    # diagnostic (not a gate): energy from the plugin counters vs the trapezoid of the sampled P_mech (aliasing)
    Ec = sum(c.pw[k] for k in COUNTERS["P_mech"])
    Es = float(np.sum(0.5 * (c.pw["P_mech"][1:] + c.pw["P_mech"][:-1]) * np.diff(c.t)))
    out["diag_counter_vs_sampled_energy"] = r3((Ec[-1] - Ec[0]) / Es) if abs(Es) > 1e-6 else None
    out["fails"] = fails
    out["pass"] = not fails
    return out


# ------------------------------------------------------------------------------------------------ statistics
def boot_ci(stat, ids, n_boot, rng, strata=None):
    ids = list(ids)
    point = stat(ids)
    strata = strata or {0: ids}
    vals = []
    for _ in range(n_boot):
        samp = []
        for members in strata.values():
            samp += [members[j] for j in rng.integers(0, len(members), len(members))]
        try:
            v = stat(samp)
        except (np.linalg.LinAlgError, ValueError, ZeroDivisionError, KeyError):
            continue
        if v is not None and np.isfinite(v):
            vals.append(v)
    if len(vals) < 0.5 * n_boot:
        return point, float("nan"), float("nan")
    lo, hi = np.percentile(vals, [2.5, 97.5])
    return point, float(lo), float(hi)


def ols(X, y):
    if np.linalg.matrix_rank(X) < X.shape[1]:
        raise ValueError("rank-deficient design")
    return np.linalg.lstsq(X, y, rcond=None)[0]


def verdict(ok, inconclusive=False):
    return "INCONCLUSIVE" if inconclusive else ("PASS" if ok else "FAIL")


def is_fixed(c, thr=None):
    if c.rec.get("controller") != "fixed":
        return False
    return thr is None or abs(float(c.rec.get("fixed_throttle", -1)) - thr) < 1e-6


def flat_steady(caps, thr=PRIMARY_THROTTLE):
    out = []
    for c in caps:
        if c.rec["test"] == "flat" and is_fixed(c, thr):
            st = c.steady()
            if st:
                out.append((c, c.seg(*st)))
    return out


def governed_speed(caps):
    """Reference speed of the governed regime: power_info 'governor_speed_m_s' (runtime value) if logged, else the
    median steady speed of fixed-throttle UPHILL slope drives (cannot run away), else of flat drives."""
    g = [float(c.info["governor_speed_m_s"]) for c in caps if "governor_speed_m_s" in c.info]
    if g:
        return float(np.median(g)), "power_info governor_speed_m_s"
    for test, cond in (("slope", lambda c: c.rec.get("direction") == "up"), ("flat", lambda c: True)):
        v = []
        for c in caps:
            if c.rec["test"] == test and is_fixed(c) and cond(c):
                st = c.steady()
                if st:
                    v.append(c.seg(*st)["vbar"])
        if v:
            return float(np.median(v)), f"median steady speed of fixed-throttle {test} drives"
    return float("nan"), "none"


# ------------------------------------------------------------------------------------------------ tests
def t0_parked(caps, P_flat):
    T = THRESHOLDS
    rows = []
    for c in caps:
        if c.rec["test"] != "parked":
            continue
        m = np.abs(c.v) < 0.02
        if m.sum() < 10:
            continue
        tt = c.t[m]
        drift = c.energy(tt[0], tt[-1]) / (tt[-1] - tt[0]) if tt[-1] > tt[0] else float("nan")
        rows.append({"capture": c.name, "n": int(m.sum()), "mean_P": float(c.P[m].mean()),
                     "p95_abs_P": float(np.percentile(np.abs(c.P[m]), 95)), "counter_drift_W": drift})
    if not rows:
        return {"verdict": "INCONCLUSIVE", "why": "no parked capture"}
    ref = P_flat if math.isfinite(P_flat) else 0.0
    lm = max(T["t0_mean_abs"][0], T["t0_mean_abs"][1] * abs(ref))
    lp = max(T["t0_p95_abs"][0], T["t0_p95_abs"][1] * abs(ref))
    ok = all(abs(r["mean_P"]) <= lm and r["p95_abs_P"] <= lp and abs(r["counter_drift_W"]) <= T["t0_counter_drift_j_per_s"]
             for r in rows)
    return {"verdict": verdict(ok), "P_flat_median_W": r3(P_flat), "limit_mean_W": r3(lm), "limit_p95_W": r3(lp),
            "rows": [{k: r3(v) if isinstance(v, float) else v for k, v in r.items()} for r in rows]}


def t1_slope(caps, n_boot, rng):
    """Uphill fixed-throttle drives at several grades + flat drives: (E_in - E_brake - dKE)/dist = F0 + m_g g sin."""
    T = THRESHOLDS
    cand, skipped = [], []
    for c in caps:
        if not is_fixed(c, PRIMARY_THROTTLE):
            continue
        if c.rec["test"] == "slope" and c.rec.get("direction") == "up":
            site = c.rec.get("site")
        elif c.rec["test"] == "flat":
            site = "flat"
        else:
            continue
        st = c.steady()
        if not st:
            skipped.append({"capture": c.name, "why": "no steady part"}); continue
        cand.append((c, site, c.seg(*st)))
    # drives far from the governed reference speed (e.g. a downhill run-away) are in another regime and are excluded,
    # never corrected
    vref, vsrc = governed_speed(caps)
    rows = []
    for c, site, sg in cand:
        if abs(sg["vbar"] - vref) > T["t1_speed_window"]:
            skipped.append({"capture": c.name, "why": f"mean speed {sg['vbar']:.2f} vs reference {vref:.2f} m/s (> "
                            f"{T['t1_speed_window']}): different regime"}); continue
        rows.append({"capture": c.name, "site": site, "y": (sg["E_in"] - sg["E_brake"] - sg["dKE"]) / sg["dist"],
                     "g_sin": c.g * sg["grade"], "grade_deg": math.degrees(math.atan(sg["grade"])), "vbar": sg["vbar"],
                     "m_sim": c.m, "P_mean": sg["P_mean"]})
    sites = sorted({r["site"] for r in rows} - {"flat"})
    if len(rows) < 5 or len(sites) < 2:
        return {"verdict": "INCONCLUSIVE", "why": f"{len(rows)} usable rows, slope sites {sites}", "skipped": skipped}
    m_sim = float(np.median([r["m_sim"] for r in rows]))
    by = dict(enumerate(rows))

    def fit(ids):
        rs = [by[i] for i in ids]
        X = np.array([[1.0, r["g_sin"]] for r in rs])
        return ols(X, np.array([r["y"] for r in rs]))

    strata = {}
    for i, r in by.items():
        strata.setdefault(r["site"], []).append(i)
    mg, lo, hi = boot_ci(lambda ids: float(fit(ids)[1]), list(by), n_boot, rng, strata)
    F0 = float(fit(list(by))[0])
    per_site = {}
    for s in sites:
        sid = strata[s]

        def ms(ids, sid=sid):
            coef = fit(ids)
            vals = [(by[i]["y"] - coef[0]) / by[i]["g_sin"] for i in ids if i in sid]
            if not vals:
                raise ValueError("site not drawn")
            return float(np.mean(vals))
        p, l, h = boot_ci(ms, list(by), n_boot, rng, strata)
        per_site[s] = {"m_site": r3(p), "ratio": r3(p / m_sim), "ci": [r3(l / m_sim), r3(h / m_sim)], "n": len(sid),
                       "mean_grade_deg": r3(np.mean([by[i]["grade_deg"] for i in sid]))}
    ratio, rlo, rhi = mg / m_sim, lo / m_sim, hi / m_sim
    ok_point = abs(ratio - 1) <= T["t1_mass_ratio_tol"]
    precise = math.isfinite(rlo) and T["t1_ci_band"][0] <= rlo and rhi <= T["t1_ci_band"][1]
    bad_site = any(abs(per_site[s]["ratio"] - 1) > T["t1_site_tol"] for s in REPLICATION_SITES if s in per_site)
    missing = [s for s in REPLICATION_SITES if s not in per_site]
    ok = ok_point and not bad_site
    return {"verdict": verdict(ok, inconclusive=ok and (not precise or bool(missing))), "m_sim_kg": r3(m_sim),
            "m_g_kg": r3(mg), "ratio": r3(ratio), "ratio_ci": [r3(rlo), r3(rhi)], "F0_N": r3(F0),
            "v_ref": r3(vref), "v_ref_source": vsrc, "per_site": per_site, "missing_replication_sites": missing, "skipped": skipped,
            "rows": [{k: r3(v) if isinstance(v, float) else v for k, v in r.items()} for r in rows]}


def t2_accel(caps):
    """Start-from-rest phase of every fixed-throttle flat drive: m_a = 2 (E - F_ss dist - dPE) / dv^2 vs m_eff."""
    T = THRESHOLDS
    rows, skipped = [], []
    cand = []
    for c in caps:
        if not (c.rec["test"] == "flat" and is_fixed(c)):
            continue
        ph = c.accel_phase(); st = c.steady()
        if not ph or not st:
            skipped.append({"capture": c.name, "why": "no acceleration phase or steady part"}); continue
        cand.append((c, ph, c.seg(*st)))
    vref, vsrc = governed_speed(caps)
    for c, ph, ss in cand:
        if abs(ss["vbar"] - vref) > T["t1_speed_window"]:      # e.g. a downhill run-away: not a powered start
            skipped.append({"capture": c.name, "why": f"steady speed {ss['vbar']:.2f} vs reference {vref:.2f} m/s: "
                            "different regime"}); continue
        a = c.seg(ph[0], ph[1])
        dv2 = a["v1"] ** 2 - a["v0"] ** 2
        if dv2 < T["t2_min_dv2"]:
            skipped.append({"capture": c.name, "why": f"dv^2 {dv2:.3f} < {T['t2_min_dv2']}"}); continue
        m_a = 2 * (a["E_in"] - a["E_brake"] - ss["F_res"] * a["dist"] - a["dPE"]) / dv2
        rows.append({"capture": c.name, "throttle": float(c.rec.get("fixed_throttle")), "m_eff": c.m_eff,
                     "m_eff_known": c.m_eff_known, "m_a": m_a, "ratio": m_a / c.m_eff, "dv2": dv2,
                     "phase_s": ph[1] - ph[0], "F_res_steady": ss["F_res"]})
    if not rows:
        return {"verdict": "INCONCLUSIVE", "why": "no usable acceleration", "skipped": skipped}
    lo, hi = T["t2_ratio_band"]
    if not all(r["m_eff_known"] for r in rows):
        hi = 1.40
    levels = {}
    for r in rows:
        levels.setdefault(r["throttle"], []).append(r["ratio"])
    med = {k: float(np.median(v)) for k, v in sorted(levels.items())}
    ok = all(lo <= v <= hi for v in med.values()) and \
        all(T["t2_each_band"][0] <= r["ratio"] <= T["t2_each_band"][1] for r in rows)
    return {"verdict": verdict(ok), "median_ratio_by_throttle": {str(k): r3(v) for k, v in med.items()},
            "band": [lo, hi], "v_ref": r3(vref), "v_ref_source": vsrc, "rows": [{k: r3(v) if isinstance(v, float) else v for k, v in r.items()} for r in rows],
            "skipped": skipped}


def strip_segments(c):
    out = []
    for st in c.route.get("strips_crossed", []):
        a0, a1 = st["along_track_m"][0] + 1.0, st["along_track_m"][1] - 1.0
        if a1 - a0 < 3.0:
            continue
        sg = c.seg(c.t_at_s(a0), c.t_at_s(a1))
        sg["surface"] = st["surface"]
        out.append(sg)
    return out


def terrain_strips(caps, select):
    per = {}
    for c in caps:
        if c.rec["test"] == "terrain" and not c.rec.get("fps_cap") and select(c):
            segs = {s["surface"]: s for s in strip_segments(c)}
            if "smooth" in segs:
                per[c.name] = (c, segs)
    return per


def t3_terrain(caps, n_boot, rng):
    T = THRESHOLDS
    res = {}
    for track in sorted({c.rec.get("track") for c in caps if c.rec["test"] == "terrain"}):
        per = terrain_strips(caps, lambda c: c.rec.get("track") == track and is_fixed(c, PRIMARY_THROTTLE))
        if len(per) < 3:
            res[track] = {"verdict": "INCONCLUSIVE", "why": f"{len(per)} fixed-{PRIMARY_THROTTLE} captures"}; continue
        out = {"n_captures": len(per)}
        mg = float(np.median([c.m * c.g for c, _ in per.values()]))
        for surf in ("coarse_rock", "fine_gravel"):
            have = [n for n in per if surf in per[n][1]]
            if len(have) < 3:
                out[surf] = {"why": "fewer than 3 captures"}; continue
            d = lambda ids, surf=surf: float(np.mean([per[i][1][surf]["F_res"] - per[i][1]["smooth"]["F_res"] for i in ids]))
            p, lo, hi = boot_ci(d, have, n_boot, rng)
            out[surf] = {"dF_res_N": r3(p), "ci": [r3(lo), r3(hi)], "grade_equiv": r3(p / mg),
                         "F_res_smooth_N": r3(np.mean([per[i][1]["smooth"]["F_res"] for i in have])),
                         "speed_surface": r3(np.mean([per[i][1][surf]["vbar"] for i in have])),
                         "speed_smooth": r3(np.mean([per[i][1]["smooth"]["vbar"] for i in have])), "n": len(have),
                         "positive": bool(math.isfinite(lo) and lo > 0),
                         "negligible": bool(abs(p / mg) < T["t3_negligible_grade"])}
        out["verdict"] = verdict(bool(out.get("coarse_rock", {}).get("positive")))
        res[track] = out
    if not res:
        return {"verdict": "INCONCLUSIVE", "why": "no terrain captures"}
    vs = [v["verdict"] for v in res.values()]
    overall = "PASS" if all(x == "PASS" for x in vs) else ("FAIL" if "FAIL" in vs else "INCONCLUSIVE")
    return {"verdict": overall, "replicated": len(res) >= 2 and overall == "PASS", "per_track": res}


def t4a_throttle(caps, n_boot, rng):
    """Throttle invariance: F_res per strip = a_(track,surface) + beta thr^2 over fixed-throttle drives; the throttle
    effect beta (thr_max^2 - thr_min^2) must be small against the coarse-smooth terrain effect. Plus slope part."""
    T = THRESHOLDS
    per = terrain_strips(caps, lambda c: is_fixed(c))
    rows = [{"capture": n, "key": (c.rec.get("track"), s), "thr": float(c.rec["fixed_throttle"]), "F": sg["F_res"],
             "v": sg["vbar"]} for n, (c, segs) in per.items() for s, sg in segs.items()]
    levels = sorted({r["thr"] for r in rows})
    out = {"levels": levels}
    if len(levels) < 2 or not any(r["key"][1] == "coarse_rock" for r in rows):
        out.update(verdict="INCONCLUSIVE", why="need terrain strips at >= 2 fixed throttles")
        return out
    keys = sorted({r["key"] for r in rows})
    capn = sorted({r["capture"] for r in rows})
    span = levels[-1] ** 2 - levels[0] ** 2
    dk = [(k, (k[0], "smooth")) for k in keys if k[1] == "coarse_rock" and (k[0], "smooth") in keys]

    def stat(ids):
        rs = [r for i in ids for r in rows if r["capture"] == i]
        if len({r["thr"] for r in rs}) < 2:
            raise ValueError("one level")
        X = np.array([[1.0 * (r["key"] == k) for k in keys] + [r["thr"] ** 2] for r in rs])
        coef = ols(X, np.array([r["F"] for r in rs]))
        dco = np.mean([coef[keys.index(a)] - coef[keys.index(b)] for a, b in dk])
        return float(coef[-1] * span / dco)
    strata = {}
    for n in capn:
        strata.setdefault(next(r["thr"] for r in rows if r["capture"] == n), []).append(n)
    rel, lo, hi = boot_ci(stat, capn, n_boot, rng, strata)
    precise = math.isfinite(lo) and -T["t4a_ci_band"] <= lo and hi <= T["t4a_ci_band"]
    ok_terr = abs(rel) <= T["t4a_rel_tol"]
    speeds = {f"{k[0]}/{k[1]}@{t:g}": r3(np.mean([r["v"] for r in rows if r["key"] == k and r["thr"] == t]))
              for k in keys for t in levels if any(r["key"] == k and r["thr"] == t for r in rows)}
    # slope part: uphill at C2 with two throttles -> (y_hi - y_lo) / (m g sin)
    sl = {}
    for c in caps:
        if c.rec["test"] == "slope" and c.rec.get("direction") == "up" and is_fixed(c) and c.rec.get("site") == "C2":
            st = c.steady()
            if st:
                sg = c.seg(*st)
                sl.setdefault(float(c.rec["fixed_throttle"]), []).append(
                    ((sg["E_in"] - sg["E_brake"] - sg["dKE"]) / sg["dist"], c.m * c.g * sg["grade"]))
    slope_part = None
    if len(sl) >= 2:
        lv = sorted(sl)
        ylo, yhi = np.mean([y for y, _ in sl[lv[0]]]), np.mean([y for y, _ in sl[lv[-1]]])
        mgs = np.mean([w for v in sl.values() for _, w in v])
        slope_part = {"levels": lv, "rel_diff": r3((yhi - ylo) / mgs), "ok": bool(abs((yhi - ylo) / mgs) <= T["t4a_slope_tol"])}
    ok = ok_terr and (slope_part is None or slope_part["ok"])
    inconc = ok and (not precise or slope_part is None)
    # diagnostic: PI vs fixed-primary on the same strips
    pi = terrain_strips(caps, lambda c: c.rec.get("controller") == "pi")
    diag = {}
    if pi:
        for k in keys:
            a = [segs[k[1]]["F_res"] for n, (c, segs) in pi.items() if c.rec.get("track") == k[0] and k[1] in segs]
            b = [r["F"] for r in rows if r["key"] == k and abs(r["thr"] - PRIMARY_THROTTLE) < 1e-6]
            if a and b:
                diag[f"{k[0]}/{k[1]}"] = {"F_pi": r3(np.mean(a)), "F_fixed": r3(np.mean(b))}
    out.update(verdict=verdict(ok, inconclusive=inconc), throttle_effect_over_terrain_effect=r3(rel),
               ci=[r3(lo), r3(hi)], slope_part=slope_part, mean_speed=speeds, diag_pi_vs_fixed=diag)
    return out


def windows(c, wlen, prior_s):
    out = []
    ct = c.ctl["t"]
    for st in c.route.get("strips_crossed", []):
        a0, a1 = st["along_track_m"][0] + 1.0, st["along_track_m"][1] - 1.0
        s = a0
        while s + wlen <= a1 + 1e-9:
            t0, t1 = c.t_at_s(s), c.t_at_s(s + wlen)
            s += wlen
            if t1 <= t0:
                continue
            sg = c.seg(t0, t1)
            pm = (ct >= t0 - prior_s) & (ct < t0)
            wm = (ct >= t0) & (ct <= t1)
            out.append({"capture": c.name, "track": c.rec.get("track"), "surface": st["surface"], "grade": sg["grade"],
                        "prior": float(np.clip(c.ctl["throttle"][pm], 0, None).mean()) if pm.any() else float("nan"),
                        "y_energy": sg["E_in"],
                        "y_mpsim": float(np.sum(np.clip(c.ctl["throttle"][wm], 0, None) * c.ctl["speed"][wm]))
                        if wm.any() else float("nan")})
    return out


def prior_vs_terrain(caps, select, n_boot, rng, wlen, prior_s):
    rows = []
    for c in caps:
        if c.rec["test"] == "terrain" and not c.rec.get("fps_cap") and select(c):
            rows += windows(c, wlen, prior_s)
    rows = [r for r in rows if all(math.isfinite(r[k]) for k in ("grade", "prior", "y_energy", "y_mpsim"))]
    capn = sorted({r["capture"] for r in rows})
    if len(capn) < 4:
        return {"verdict": "INCONCLUSIVE", "why": f"{len(capn)} captures (< 4)"}
    tracks = sorted({r["track"] for r in rows})

    def design(rs, kind):
        loc = [[1.0 * (r["track"] == t) for t in tracks] for r in rs]
        ex = [[r["prior"]] for r in rs] if kind == "prior" else \
            [[1.0 * (r["surface"] == s) for s in ("fine_gravel", "coarse_rock")] + [r["grade"]] for r in rs]
        return np.array([a + b for a, b in zip(loc, ex)])

    idx = {n: [i for i, r in enumerate(rows) if r["capture"] == n] for n in capn}
    res = {}
    for target in ("y_energy", "y_mpsim"):
        y = np.array([r[target] for r in rows])
        pred = {}
        for kind in ("prior", "terrain"):
            p = np.full(len(rows), np.nan)
            for held in capn:
                tr = [i for i in range(len(rows)) if rows[i]["capture"] != held]
                coef = np.linalg.lstsq(design([rows[i] for i in tr], kind), y[tr], rcond=None)[0]
                p[idx[held]] = design([rows[i] for i in idx[held]], kind) @ coef
            pred[kind] = p
        rm = lambda k, ids: float(np.sqrt(np.mean((pred[k][[i for n in ids for i in idx[n]]] -
                                                      y[[i for n in ids for i in idx[n]]]) ** 2)))
        d = boot_ci(lambda ids: rm("terrain", ids) - rm("prior", ids), capn, n_boot, rng)
        res[target] = {"rmse_terrain": r3(rm("terrain", capn)), "rmse_prior": r3(rm("prior", capn)),
                       "rmse_constant": r3(np.std(y)), "terrain_minus_prior": r3(d[0]), "ci": [r3(d[1]), r3(d[2])],
                       "terrain_wins": bool(math.isfinite(d[2]) and d[2] < 0)}
    ye = np.array([r["y_energy"] for r in rows]); ym = np.array([r["y_mpsim"] for r in rows])
    r2 = float(np.corrcoef(ye, ym)[0, 1] ** 2) if ye.std() > 0 and ym.std() > 0 else float("nan")
    return {"verdict": verdict(res["y_energy"]["terrain_wins"]), "n_windows": len(rows), "n_captures": len(capn),
            "targets": res, "diag_r2_signal_vs_mpsim": r3(r2)}


def t4b_prior(caps, n_boot, rng, wlen, prior_s):
    prim = prior_vs_terrain(caps, lambda c: is_fixed(c), n_boot, rng, wlen, prior_s)
    pi = prior_vs_terrain(caps, lambda c: c.rec.get("controller") == "pi", n_boot, rng, wlen, prior_s)
    prim["diag_pi_protocol"] = pi
    return prim


def t5_turn(caps, n_boot, rng):
    """Model-limit check: SIM_SIGNALS.md predicts ~0 extra wheel power in turns (yaw torque on the chassis)."""
    T = THRESHOLDS
    straight = [sg["F_res"] for _, sg in flat_steady(caps)]
    mg = float(np.median([c.m * c.g for c in caps])) if caps else float("nan")
    turns = {}
    for c in caps:
        if c.rec["test"] != "turn" or not is_fixed(c, PRIMARY_THROTTLE):
            continue
        R = float(c.rec["radius_m"]); s0 = math.pi * R / 2; s1 = float(c.s[-1]) - 1.0
        if s1 - s0 < 3.0:
            continue
        t0, t1 = c.t_at_s(s0), c.t_at_s(s1)
        sg = c.seg(t0, t1)
        m = (c.t >= t0) & (c.t <= t1)
        wz = np.gradient(c.yaw, c.t)[m]
        row = {"capture": c.name, "F_res": sg["F_res"], "vbar": sg["vbar"],
               "R_eff": sg["vbar"] / float(np.mean(np.abs(wz))) if np.mean(np.abs(wz)) > 0 else float("nan")}
        if "tau_yaw_ctrl" in c.pw and "wz" in c.pw:
            row["P_yaw_ctrl_mean_W"] = float((c.pw["tau_yaw_ctrl"] * c.pw["wz"])[m].mean())
        turns.setdefault(R, []).append(row)
    if len(straight) < 2 or not turns:
        return {"verdict": "INCONCLUSIVE", "why": "need >= 2 flat fixed-throttle drives and turn drives"}
    out, present = {}, []
    for R, rs in sorted(turns.items()):
        ids = [("t", i) for i in range(len(rs))] + [("s", i) for i in range(len(straight))]
        strata = {"t": ids[:len(rs)], "s": ids[len(rs):]}
        st = lambda sel, rs=rs: float(np.mean([rs[i]["F_res"] for k, i in sel if k == "t"]) -
                                      np.mean([straight[i] for k, i in sel if k == "s"]))
        p, lo, hi = boot_ci(st, ids, n_boot, rng, strata)
        pres = bool(math.isfinite(lo) and lo > 0 and abs(p / mg) >= T["t5_negligible_grade"])
        present.append(pres)
        out[f"R{R:g}"] = {"dF_res_N": r3(p), "ci": [r3(lo), r3(hi)], "grade_equiv": r3(p / mg), "turn_cost_present": pres,
                          "R_eff_m": r3(np.median([r["R_eff"] for r in rs])), "n": len(rs),
                          "P_yaw_ctrl_mean_W": r3(np.mean([r["P_yaw_ctrl_mean_W"] for r in rs]))
                          if all("P_yaw_ctrl_mean_W" in r for r in rs) else None}
    v = "PRESENT" if all(present) else ("LIMIT_CONFIRMED" if not any(present) else "MIXED")
    return {"verdict": v, "F_res_straight_N": r3(np.mean(straight)), "per_radius": out,
            "meaning": "LIMIT_CONFIRMED = turning costs no wheel energy (as SIM_SIGNALS.md predicts); PRESENT = it does "
                       "(contradicts the source reading: investigate before using)"}


def t6_closure(caps):
    T = THRESHOLDS
    segs, crr = [], []
    for c in caps:
        if c.rec["test"] in ("parked", "turn"):
            continue
        st = c.steady()
        if not st:
            continue
        s0, s1 = float(np.interp(st[0], c.t, c.s)), float(np.interp(st[1], c.t, c.s))
        s = s0
        while s + 5.0 <= s1 + 1e-9:
            sg = c.seg(c.t_at_s(s), c.t_at_s(s + 5.0))
            tol = T["t6_tol_frac"] * (abs(sg["E_in"]) + abs(sg["dPE"]) + abs(sg["dKE"]) + abs(sg["E_brake"]))
            segs.append({"capture": c.name, "D": sg["D"], "tol": tol, "ok": sg["D"] >= -tol,
                         "hard": sg["D"] < -T["t6_hard_mult"] * tol})
            s += 5.0
        parts = [c.seg(*st)] if c.rec["test"] == "flat" else \
            [x for x in strip_segments(c) if x["surface"] == "smooth"] if c.rec["test"] == "terrain" else []
        for sg in parts:
            if abs(sg["grade"]) < 0.02 and sg["dist"] > 2:
                crr.append((sg["D"] - sg["E_brake"]) / (c.m * c.g * sg["dist"]))
    if not segs:
        return {"verdict": "INCONCLUSIVE", "why": "no segments"}
    share = float(np.mean([x["ok"] for x in segs])); hard = int(sum(x["hard"] for x in segs))
    cm = float(np.median(crr)) if crr else float("nan")
    ok = share >= T["t6_share"] and hard == 0 and T["t6_crr_band"][0] <= cm <= T["t6_crr_band"][1]
    return {"verdict": verdict(ok, inconclusive=not crr), "n_segments": len(segs), "share_D_nonneg": r3(share),
            "n_hard_violations": hard, "crr_equiv_median": r3(cm), "crr_n": len(crr),
            "worst": sorted(({"capture": x["capture"], "D": r3(x["D"]), "tol": r3(x["tol"])} for x in segs),
                            key=lambda x: x["D"])[:5]}


def t7_framerate(caps):
    """Same lane/direction/throttle with and without an FPS cap: energy per metre per strip must agree."""
    T = THRESHOLDS
    capd = [c for c in caps if c.rec["test"] == "terrain" and c.rec.get("fps_cap") and is_fixed(c)]
    if not capd:
        return {"verdict": "INCONCLUSIVE", "why": "no FPS-capped capture"}
    rows = []
    for c in capd:
        mates = [m for m in caps if m.rec["test"] == "terrain" and not m.rec.get("fps_cap") and is_fixed(m)
                 and m.rec.get("track") == c.rec.get("track") and m.rec.get("lane") == c.rec.get("lane")
                 and m.rec.get("direction") == c.rec.get("direction")
                 and m.rec.get("fixed_throttle") == c.rec.get("fixed_throttle")]
        if not mates:
            continue
        a = {s["surface"]: s["epm"] for s in strip_segments(c)}
        b = {}
        for m in mates:
            for s in strip_segments(m):
                b.setdefault(s["surface"], []).append(s["epm"])
        ref = np.mean(b.get("coarse_rock", [np.nan]))
        for surf, val in a.items():
            if surf in b:
                rows.append({"capture": c.name, "surface": surf, "epm_capped": val, "epm_normal": float(np.mean(b[surf])),
                             "rel_to_coarse": (val - float(np.mean(b[surf]))) / ref if ref else float("nan")})
    if not rows:
        return {"verdict": "INCONCLUSIVE", "why": "no matching uncapped drive"}
    worst = max(abs(r["rel_to_coarse"]) for r in rows)
    return {"verdict": verdict(worst <= T["t7_rel_tol"]), "max_abs_rel_diff": r3(worst),
            "rows": [{k: r3(v) if isinstance(v, float) else v for k, v in r.items()} for r in rows]}


# ------------------------------------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--manifest", type=Path, nargs="+", required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--allow-fixture", action="store_true")
    ap.add_argument("--signal", default="P_mech")
    ap.add_argument("--n-boot", type=int, default=5000)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--window-m", type=float, default=1.5)
    ap.add_argument("--prior-s", type=float, default=5.0)
    ap.add_argument("--primary-throttle", type=float, default=PRIMARY_THROTTLE,
                    help="pre-registered primary fixed throttle (VALIDATION_PLAN.md sections 4 and 6)")
    a = ap.parse_args()
    globals()["PRIMARY_THROTTLE"] = a.primary_throttle
    rng = np.random.default_rng(a.seed)
    recs = []
    for mf in a.manifest:
        for line in mf.read_text().splitlines():
            if line.strip():
                rec = json.loads(line)
                if not Path(rec["capture"]).is_absolute() and not (REPO / rec["capture"]).exists():
                    rec["capture"] = str((mf.parent / rec["capture"]).resolve())
                recs.append(rec)
    caps, excluded, gate_rows, fixture = [], [], {}, False
    for rec in recs:
        try:
            c = Capture(rec, a.signal)
        except (OSError, ValueError, KeyError) as ex:
            excluded.append({"capture": rec["capture"], "why": f"load: {ex}"}); continue
        dom = {rec.get("domain"), c.info.get("domain")} - {None}
        if "fixture" in dom:
            fixture = True
            if not a.allow_fixture:
                sys.exit(f"REFUSED: {c.name} is FIXTURE data (domain 'fixture'); pass --allow-fixture to test the code")
        elif dom != {"sim"}:
            excluded.append({"capture": c.name, "why": f"domain {sorted(dom)} is not 'sim'"}); continue
        g = gates(c)
        gate_rows[c.name] = g
        if not g["pass"]:
            excluded.append({"capture": c.name, "why": "; ".join(g["fails"])}); continue
        caps.append(c)
    stamp = "FIXTURE (synthetic, code test only - NOT a result)" if fixture else "simulation"
    fl = flat_steady(caps)
    P_flat = float(np.median([sg["P_mean"] for _, sg in fl])) if fl else float("nan")
    t = {"T0_parked": t0_parked(caps, P_flat), "T1_slope": t1_slope(caps, a.n_boot, rng), "T2_accel": t2_accel(caps),
         "T3_terrain": t3_terrain(caps, a.n_boot, rng), "T4a_throttle_invariance": t4a_throttle(caps, a.n_boot, rng),
         "T4b_prior_throttle": t4b_prior(caps, a.n_boot, rng, a.window_m, a.prior_s),
         "T5_turning": t5_turn(caps, a.n_boot, rng), "T6_energy_closure": t6_closure(caps),
         "T7_frame_rate": t7_framerate(caps)}
    ok = lambda ks: all(t[k]["verdict"] == "PASS" for k in ks)
    physics = ("T0_parked", "T1_slope", "T2_accel", "T6_energy_closure", "T7_frame_rate")
    control = ("T4a_throttle_invariance", "T4b_prior_throttle")
    validated = ok(physics) and ok(control)
    decision = {"physics_consistent": ok(physics), "controller_independent": ok(control),
                "terrain_sensitive": t["T3_terrain"]["verdict"] == "PASS",
                "physical_signal_validated": validated,
                "usable_as_Mp_for_terrain_maps": validated and t["T3_terrain"]["verdict"] == "PASS",
                "turning_cost": t["T5_turning"]["verdict"],
                "rule": "physics_consistent = " + ", ".join(physics) + " PASS; controller_independent = " +
                        ", ".join(control) + " PASS (both are judged against the terrain effect, so a terrain-blind "
                        "signal cannot pass them); validated = both; usable for terrain Mp maps = validated AND T3 PASS; "
                        "T5 is a model-limit check (LIMIT_CONFIRMED expected), reported, never corrected"}
    report = {"what": f"Power-signal physics validation ({a.signal}); {stamp}", "domain": "fixture" if fixture else "sim",
              "signal": a.signal, "primary_throttle": PRIMARY_THROTTLE, "thresholds": THRESHOLDS,
              "n_captures": len(recs), "n_used": len(caps), "excluded": excluded, "gates": gate_rows, "tests": t,
              "decision": decision}
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "validation_report.json").write_text(json.dumps(report, indent=1, default=str))

    def key(k, v):
        if "why" in v and k != "T4b_prior_throttle":
            return v["why"]
        if k == "T0_parked":
            return f"mean P {[r['mean_P'] for r in v['rows']]} W (limit {v['limit_mean_W']}), counter drift " \
                   f"{[r['counter_drift_W'] for r in v['rows']]} W"
        if k == "T1_slope":
            return f"m_g/m_sim {v['ratio']} CI {v['ratio_ci']} (m_sim {v['m_sim_kg']} kg, F0 {v['F0_N']} N); per site " + \
                   ", ".join(f"{s} {x['ratio']} @{x['mean_grade_deg']} deg" for s, x in v["per_site"].items())
        if k == "T2_accel":
            return f"median m_a/m_eff by throttle {v['median_ratio_by_throttle']} (band {v['band']})"
        if k == "T3_terrain":
            return "; ".join(f"{tr}: coarse dF {x.get('coarse_rock', {}).get('dF_res_N')} N CI "
                             f"{x.get('coarse_rock', {}).get('ci')} ({x.get('coarse_rock', {}).get('grade_equiv')} g), "
                             f"fine dF {x.get('fine_gravel', {}).get('dF_res_N')} N" for tr, x in v["per_track"].items())
        if k == "T4a_throttle_invariance":
            return f"throttle effect / terrain effect {v.get('throttle_effect_over_terrain_effect')} CI {v.get('ci')}; " \
                   f"slope part {v.get('slope_part')}"
        if k == "T4b_prior_throttle":
            if "targets" not in v:
                return v.get("why", "")
            y = v["targets"]["y_energy"]; m = v["targets"]["y_mpsim"]
            pi = v.get("diag_pi_protocol", {})
            pis = f"; PI protocol: terrain {pi['targets']['y_energy']['rmse_terrain']} vs prior " \
                  f"{pi['targets']['y_energy']['rmse_prior']}" if "targets" in pi else ""
            return (f"fixed: terrain {y['rmse_terrain']} vs prior {y['rmse_prior']} (diff CI {y['ci']}); Mp_sim terrain "
                    f"{m['rmse_terrain']} vs prior {m['rmse_prior']}; R2(signal, Mp_sim) {v['diag_r2_signal_vs_mpsim']}{pis}")
        if k == "T5_turning":
            return "; ".join(f"{r}: dF {x['dF_res_N']} N CI {x['ci']}" for r, x in v["per_radius"].items())
        if k == "T6_energy_closure":
            return f"D>=-tol share {v['share_D_nonneg']}, hard {v['n_hard_violations']}, C_rr-equivalent median " \
                   f"{v['crr_equiv_median']}"
        if k == "T7_frame_rate":
            return f"max |diff| / coarse energy per m {v['max_abs_rel_diff']}"
        return ""
    L = [f"# Power-signal validation report — {stamp}", "",
         f"Signal `{a.signal}`; captures {len(recs)}, used {len(caps)}, excluded {len(excluded)}. Plan: "
         "`results/20261003_power_model/VALIDATION_PLAN.md`.", ""]
    if fixture:
        L += ["> **FIXTURE DATA.** Synthetic captures from `make_fixture.py`: they only check that the code runs and "
              "that the tests separate a physical signal from artefacts. Nothing here is a result.", ""]
    L += ["| test | verdict | key numbers |", "|---|---|---|"] + \
         [f"| {k} | **{v['verdict']}** | {key(k, v)} |" for k, v in t.items()]
    L += ["", f"**Decision:** physics-consistent = {decision['physics_consistent']}; controller-independent = "
          f"{decision['controller_independent']}; terrain-sensitive = {decision['terrain_sensitive']}; usable as Mp "
          f"for terrain maps = {decision['usable_as_Mp_for_terrain_maps']}; turning cost = {decision['turning_cost']}.",
          "", f"Rule: {decision['rule']}.", ""]
    if excluded:
        L += ["## Excluded captures", ""] + [f"- `{x['capture']}`: {x['why']}" for x in excluded] + [""]
    L += ["Full numbers: `validation_report.json`."]
    (a.out / "VALIDATION_REPORT.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
