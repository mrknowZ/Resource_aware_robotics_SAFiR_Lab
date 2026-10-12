#!/usr/bin/env python3
"""Outcome labels of driven trajectories, per window and per drive (simulation captures).

Step 1 of docs/plans/TRAJECTORY_OUTCOME_PLAN_2026-10-01.md. Each drive is cut into consecutive windows of
--window-m (default 2.5 m, the patch size) of driven track distance, starting at motion start, and each window gets:
  time       t0, t1 = first time the track distance reaches each boundary (linear between pose rows)
  speed      v_real = window length / (t1 - t0); v_ref = metadata target speed; dv = v_ref - v_real; ratio = v_real / v_ref;
             v_min_1s, v_sd_1s = minimum and spread of the 1 s moving-average ground speed inside the window (dips)
  vibration  Mz from check_capture.segment_stats (genuine IMU updates, 100 Hz, Welch, 1-15 Hz, ln(1 + band power));
             Momega = mean of sqrt(wx^2 + wy^2) over the genuine IMU updates; w_peak = its maximum
  tilt       max |roll|, max |pitch| and their range (max - min), degrees, from the pose quaternions in the window
  tracking   mean and max distance from the reference: the planned lane line, or the waypoint polyline of a path drive
  surface    analyze_drive_test.region_of at the window's start, middle and end; 'boundary' when they differ
  lidar      d_min (m, nearest point > 0.5 m above a per-scan ground plane, 0.8-20 m away) and area_new_m2 (0.5 m
             world cells first seen within 15 m in this window), when Husky1/lidar/ exists (Step 2 on; prototype
             definitions from results/20261001_step2_brake_logging/lidar_check.py); None otherwise
  commands   throttle_mean, brake_mean and new collisions in the window, from Husky1/control.txt when the capture has
             one (captures from 2026-10-01 Step 2 on); None otherwise
  phase      'start' (first window, from standstill), 'end' (last complete window, braking), 'cruise'; a stuck drive
             ends with a partial 'stall' window that runs to the last pose; a finished drive's remainder >= 0.5 m is 'tail'
  (2026-10-06, Step 3 preparation; columns appended after the earlier ones, which are unchanged)
  reference  v_ref_reach = min(v_ref, governor 0.85 m/s: the simulated Husky cannot exceed it on level ground,
             results/20261003_power_model/SIM_SIGNALS.md), ratio_reach = v_real / v_ref_reach;
             kappa_ref = mean |curvature| of the reference polyline at the vertices nearest to the window's poses (1/m;
             0 for a straight lane); kappa_drv = |heading change| / window length (driven, 1/m)
  slope      grade_deg = climb angle along the driven track from the pose height (NED z down; + = uphill);
             pitch_mean (deg, from the quaternions)
  energy     E_shaft_ss_J, E_trac_ss_J = wheel energy in the window, summed over the 4 wheels, from the per-physics-substep
             counters Husky1/power.txt Ess_* / Etr_* (wheel_energy_to_power.py; plugin branch substep-energy), linear
             between rows; e_shaft_ss_J_m = per metre; P_shaft_ss_W = mean power. None when the capture has no substep
             counters. energy_status = 'unvalidated': simulated Chaos wheel shaft/traction energy, NOT battery energy;
             its validation (results/20261003_power_model/VALIDATION_PLAN.md) is still running
  flags      ';'-joined, never used to drop a window: slow (ratio_reach < 0.5), stopped (1 s speed < 0.05 m/s inside),
             stall (stuck drive's last window), turning (kappa_drv >= 0.1 1/m), steep (|grade| >= 3 deg), collision
Per drive: driven length L, time T from motion start to the stop (to the last pose when stuck), nominal time
L / v_ref, time lost T - nominal, time lost inside cruise windows, completed / stuck; total substep wheel energy
(E_shaft_ss_J, E_trac_ss_J, energy_status) and, with --manifest, the manifest fields of the capture (prefixed m_).
A layout without strips (bare ground, e.g. the power-validation slope and flat drives) labels every window 'bare'.

No speed gates: slow, stalled and accelerating windows are kept and flagged. The dataset label gates
(ml/aerial_features/pipeline.py: 0.3-1.5 m/s, <= 15 % speed change, yaw rate) are deliberately not applied.

--summary adds per-surface means of the cruise windows with a 95 % cluster bootstrap by drive, and differences
against --reference-surface (default smooth) from the same resamples.

Inputs : capture folders (Husky1/pose_world_frame.txt, Husky1/imu.txt, metadata.json, route.json with the layout path).
        --manifest FILE.jsonl (repeatable): captures listed in capture-wrapper manifests ({"capture": ..., fields});
        given captures and manifest captures are combined.
Outputs: <out>/segments.csv, <out>/drives.csv, <out>/outcomes.json; with --summary also <out>/by_surface.json and
         <out>/OUTCOMES.md.
Interpreter: /home/holetown/hercules_ws/herculesvenv/bin/python (check_capture imports the AirSim client module; no
         simulator connection is opened). The pure functions import without it (scripts/tests use /usr/bin/python3).
Example:
  trajectory_outcomes.py experiments/20261001_*_bev_tt*_capture --out results/X/bev --summary
"""

if __package__:
    from .field.output_safety import guard_outputs, add_overwrite_argument
else:
    try:
        from field.output_safety import guard_outputs, add_overwrite_argument
    except ModuleNotFoundError:  # file-based test imports from the repository root
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument
import argparse
import csv
import json
import math
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent
MOTION_M = 0.05     # track distance that counts as moving (a parked Husky jitters ~1e-6 m, steps < 1 mm are ignored)
MIN_TAIL_M = 0.5    # a finished drive's remainder shorter than this is dropped
LIDAR_CELL_M, LIDAR_AREA_R_M, LIDAR_OBST_H_M, LIDAR_SELF_R_M, LIDAR_OBST_R_M = 0.5, 15.0, 0.5, 0.8, 20.0
GOVERNOR_M_S = 0.85    # MaxRPM 500 / (gear 3.0 x final 3.08) x wheel radius 0.15 m (SIM_SIGNALS.md; power_info.json)
TURN_KAPPA, SLOW_RATIO, STOP_V, STEEP_DEG = 0.1, 0.5, 0.05, 3.0
ENERGY_STATUS = "unvalidated"   # simulated wheel energy; validation running (VALIDATION_PLAN.md amendment 2026-10-06)
SUMMARY_VARS = ["ratio", "dv", "v_min_1s", "v_sd_1s", "Mz", "Momega", "w_peak", "roll_range", "pitch_range",
                "tilt_max", "xte_max", "throttle_mean", "brake_mean", "d_min", "area_new_m2"]
CONTROL_COLS = ["t", "n", "e", "yaw_deg", "ref_n", "ref_e", "ref_yaw_deg", "v_ref", "speed", "throttle", "brake",
                "steering", "rpm", "xte", "new_collision"]   # Husky1/control.txt (drive_straight_capture.py, 2026-10-01+)


def crossing_times(t, s, marks):
    """First time the non-decreasing track distance s reaches each mark (linear between rows); NaN if never."""
    t = np.asarray(t, float)
    s = np.asarray(s, float)
    out = []
    for b in np.atleast_1d(marks):
        i = int(np.searchsorted(s, b, side="left"))     # first row with s >= b, so s[i-1] < b <= s[i]
        if i >= len(s):
            out.append(np.nan)
        elif i == 0:
            out.append(float(t[0]))
        else:
            f = (b - s[i - 1]) / (s[i] - s[i - 1])
            out.append(float(t[i - 1] + f * (t[i] - t[i - 1])))
    return np.array(out)


def windows_from_track(t, s, window_m, stuck=False):
    """Consecutive windows of window_m from motion start to the stop: dicts a, b (m), t0, t1 (s), phase."""
    t = np.asarray(t, float)
    s = np.asarray(s, float)
    s_end = float(s[-1])
    if s_end < MOTION_M + window_m:
        return []
    marks = MOTION_M + window_m * np.arange(int((s_end - MOTION_M) // window_m) + 1)
    tm = crossing_times(t, s, marks)
    wins = [{"a": float(marks[k]), "b": float(marks[k + 1]), "t0": float(tm[k]), "t1": float(tm[k + 1]),
             "phase": "cruise"} for k in range(len(marks) - 1)]
    wins[0]["phase"] = "start"
    if stuck:
        wins.append({"a": float(marks[-1]), "b": s_end, "t0": float(tm[-1]), "t1": float(t[-1]), "phase": "stall"})
    else:
        if len(wins) > 1:
            wins[-1]["phase"] = "end"
        if s_end - marks[-1] >= MIN_TAIL_M:
            t_stop = float(crossing_times(t, s, [s_end])[0])
            wins.append({"a": float(marks[-1]), "b": s_end, "t0": float(tm[-1]), "t1": t_stop, "phase": "tail"})
    return wins


def moving_speed(t, s, span_s=1.0):
    """Ground speed at each pose row: track-distance steps over time, centred moving average over span_s."""
    t = np.asarray(t, float)
    s = np.asarray(s, float)
    v = np.diff(s) / np.diff(t)
    v = np.r_[v[:1], v]
    k = max(1, int(round(span_s / np.median(np.diff(t)))))
    pad = np.pad(v, (k // 2, k - 1 - k // 2), mode="edge")
    return np.convolve(pad, np.ones(k) / k, mode="valid")


def ground_height(p, z_guess=0.39):
    """Height above a ground plane fitted to one LiDAR scan (sensor frame, NED: z down); two passes, inliers 0.15 m."""
    r = np.hypot(p[:, 0], p[:, 1])
    near = (r > 1.0) & (r < 4.0)
    z0 = float(np.median(p[near, 2])) if near.sum() > 20 else z_guess
    k = (r > 1.0) & (r < 10.0) & (np.abs(p[:, 2] - z0) < 0.5)
    coef = np.array([z0, 0.0, 0.0])
    for _ in range(2):
        if k.sum() >= 3:
            coef = np.linalg.lstsq(np.c_[np.ones(k.sum()), p[k, 0], p[k, 1]], p[k, 2], rcond=None)[0]
        res = p[:, 2] - (coef[0] + coef[1] * p[:, 0] + coef[2] * p[:, 1])
        k = (r > 1.0) & (r < 10.0) & (np.abs(res) < 0.15)
    return -res


def lidar_scan_outcomes(h, veh_t, veh_xy, veh_yaw):
    """Per LiDAR scan of a capture folder h: (t, d_min or nan, set of world cells seen). Points are in the sensor frame
    turning with the vehicle (verified 2026-10-01); placed with the nearest vehicle pose; all-zero rows dropped."""
    files = sorted(h.glob("lidar/*.npy"), key=lambda f: float(f.stem))
    out = []
    for f in files:
        t = float(f.stem)
        p = np.load(f)
        p = p[np.any(p != 0, axis=1)]
        if len(p) < 50:
            continue
        j = int(np.argmin(np.abs(veh_t - t)))
        c, s_ = math.cos(veh_yaw[j]), math.sin(veh_yaw[j])
        r = np.hypot(p[:, 0], p[:, 1])
        hgt = ground_height(p)
        ob = (hgt > LIDAR_OBST_H_M) & (r > LIDAR_SELF_R_M) & (r < LIDAR_OBST_R_M)
        k = (r > LIDAR_SELF_R_M) & (r < LIDAR_AREA_R_M)
        w = np.c_[c * p[k, 0] - s_ * p[k, 1], s_ * p[k, 0] + c * p[k, 1]] + veh_xy[j]
        out.append((t, float(r[ob].min()) if ob.any() else float("nan"),
                    set(map(tuple, np.floor(w / LIDAR_CELL_M).astype(int)))))
    return out


def roll_pitch_deg(q):
    """Roll and pitch in degrees from quaternions [w, x, y, z] (AirSim NED, Z-Y-X convention)."""
    w, x, y, z = np.atleast_2d(np.asarray(q, float)).T
    roll = np.degrees(np.arctan2(2 * (w * x + y * z), 1 - 2 * (x * x + y * y)))
    pitch = np.degrees(np.arcsin(np.clip(2 * (w * y - z * x), -1.0, 1.0)))
    return roll, pitch


def distance_to_polyline(p, poly):
    """Distance of each point p (N x 2) to the polyline poly (M x 2, M >= 2)."""
    p = np.atleast_2d(np.asarray(p, float))
    poly = np.asarray(poly, float)
    a, ab = poly[:-1], np.diff(poly, axis=0)
    l2 = np.maximum((ab ** 2).sum(1), 1e-12)
    u = np.clip(((p[:, None, :] - a[None]) * ab[None]).sum(2) / l2[None], 0.0, 1.0)
    proj = a[None] + u[..., None] * ab[None]
    return np.sqrt(((p[:, None, :] - proj) ** 2).sum(2)).min(1)


def polyline_curvature(poly):
    """|curvature| (1/m) at every vertex of a polyline (three-point circumcircle; 0 at the two ends and if M < 3)."""
    p = np.asarray(poly, float)
    k = np.zeros(len(p))
    if len(p) < 3:
        return k
    a, b, c = p[:-2], p[1:-1], p[2:]
    den = np.linalg.norm(b - a, axis=1) * np.linalg.norm(c - b, axis=1) * np.linalg.norm(c - a, axis=1)
    cross = np.abs((b - a)[:, 0] * (c - a)[:, 1] - (b - a)[:, 1] * (c - a)[:, 0])
    k[1:-1] = np.where(den > 1e-12, 2 * cross / np.maximum(den, 1e-12), 0.0)
    return k


def window_ref_curvature(ref_line, kappa_v, pts):
    """Mean reference curvature at the polyline vertices nearest to the window's poses pts (N x 2)."""
    pts = np.atleast_2d(np.asarray(pts, float))
    if len(pts) == 0:
        return None
    ref = np.asarray(ref_line, float)
    j = np.argmin(((pts[:, None, :] - ref[None]) ** 2).sum(2), axis=1)
    return float(np.mean(kappa_v[j]))


def heading_curvature(yaw, s):
    """Driven curvature: |unwrapped heading change| / track length over the samples (1/m); None if < 0.1 m."""
    yaw, s = np.asarray(yaw, float), np.asarray(s, float)
    if len(yaw) < 2 or s[-1] - s[0] < 0.1:
        return None
    return float(abs(np.unwrap(yaw)[-1] - np.unwrap(yaw)[0]) / (s[-1] - s[0]))


def read_power(h):
    """Husky1/power.txt columns as a dict (header '# t ...'); None if absent or without substep counters."""
    f = h / "power.txt"
    if not f.exists():
        return None
    with open(f) as fh:
        cols = fh.readline().lstrip("#").split()
    if not all(f"{p}_{w}" in cols for p in ("Ess", "Etr") for w in ("fl", "fr", "rl", "rr")):
        return None
    d = np.loadtxt(f, comments="#", ndmin=2)
    out = {c: d[:, i] for i, c in enumerate(cols)}
    if "ss_substeps" in out and not np.nanmax(out["ss_substeps"]) > 0:
        return None
    out["Ess_sum"] = sum(out[f"Ess_{w}"] for w in ("fl", "fr", "rl", "rr"))
    out["Etr_sum"] = sum(out[f"Etr_{w}"] for w in ("fl", "fr", "rl", "rr"))
    return out


def energy_between(pw, key, t0, t1):
    """Increase of the cumulative counter pw[key] between t0 and t1 (linear between rows); None outside the log."""
    t = pw["t"]
    if t0 < t[0] or t1 > t[-1]:
        return None
    return float(np.interp(t1, t, pw[key]) - np.interp(t0, t, pw[key]))


def window_flags(row):
    """Flags of one window row (never used to drop it)."""
    f = []
    if row.get("ratio_reach") is not None and np.isfinite(row["ratio_reach"]) and row["ratio_reach"] < SLOW_RATIO:
        f.append("slow")
    if row.get("v_min_1s") is not None and row["v_min_1s"] < STOP_V:
        f.append("stopped")
    if row.get("phase") == "stall":
        f.append("stall")
    if row.get("kappa_drv") is not None and row["kappa_drv"] >= TURN_KAPPA:
        f.append("turning")
    if row.get("grade_deg") is not None and abs(row["grade_deg"]) >= STEEP_DEG:
        f.append("steep")
    if row.get("collisions"):
        f.append("collision")
    return ";".join(f)


def surface_of(labels):
    """One label when the window's sampled regions agree, else 'boundary'."""
    return labels[0] if len(set(labels)) == 1 else "boundary"


def drive_summary(t, s, wins, v_ref, stuck):
    """Per-drive time outcomes from the track and its windows."""
    s_end = float(s[-1])
    t_move = float(crossing_times(t, s, [MOTION_M])[0])
    t_stop = float(t[-1]) if stuck else float(crossing_times(t, s, [s_end])[0])
    length = s_end - MOTION_M
    total = t_stop - t_move
    cruise = [w for w in wins if w["phase"] == "cruise"]
    return {"L_m": length, "T_s": total, "T_nominal_s": length / v_ref, "time_lost_s": total - length / v_ref,
            "cruise_time_lost_s": float(sum((w["t1"] - w["t0"]) - (w["b"] - w["a"]) / v_ref for w in cruise))}


def cluster_bootstrap(rows, var, surfaces, reference, n_boot=5000, seed=0):
    """Per-surface mean of rows[var] with a 95 % bootstrap interval resampling whole drives; differences vs reference."""
    drives = sorted({r["drive"] for r in rows})
    di = {d: i for i, d in enumerate(drives)}
    sums = np.zeros((len(drives), len(surfaces)))
    cnts = np.zeros((len(drives), len(surfaces)))
    for r in rows:
        v = r.get(var)
        if r["surface"] in surfaces and v is not None and np.isfinite(v):
            sums[di[r["drive"]], surfaces.index(r["surface"])] += v
            cnts[di[r["drive"]], surfaces.index(r["surface"])] += 1
    with np.errstate(invalid="ignore", divide="ignore"):
        point = sums.sum(0) / cnts.sum(0)
        idx = np.random.default_rng(seed).integers(0, len(drives), (n_boot, len(drives)))
        boot = sums[idx].sum(1) / cnts[idx].sum(1)
    out = {}
    ref = surfaces.index(reference) if reference in surfaces else None
    for j, sname in enumerate(surfaces):
        col = boot[:, j][np.isfinite(boot[:, j])]
        out[sname] = {"n_windows": int(cnts[:, j].sum()), "n_drives": int((cnts[:, j] > 0).sum()),
                      "mean": float(point[j]) if np.isfinite(point[j]) else None,
                      "ci95": [float(x) for x in np.percentile(col, [2.5, 97.5])] if len(col) else None}
        if ref is not None and j != ref:
            d = boot[:, j] - boot[:, ref]
            d = d[np.isfinite(d)]
            out[sname][f"minus_{reference}"] = {
                "diff": float(point[j] - point[ref]) if np.isfinite(point[j] - point[ref]) else None,
                "ci95": [float(x) for x in np.percentile(d, [2.5, 97.5])] if len(d) else None}
    return out


def analyze_capture(cap, window_m):
    """Windows and drive outcomes of one capture folder (needs check_capture, i.e. herculesvenv)."""
    sys.path.insert(0, str(REPO / "scripts"))
    from check_capture import segment_stats, track_distance   # noqa: E402
    from analyze_drive_test import region_of                   # noqa: E402

    meta = json.loads((cap / "metadata.json").read_text())
    route = json.loads((cap / "route.json").read_text())
    layout = json.loads((REPO / route["layout"]).read_text())
    pose = np.loadtxt(cap / "Husky1/pose_world_frame.txt", ndmin=2)
    imu = np.loadtxt(cap / "Husky1/imu.txt", ndmin=2)
    t, s = pose[:, 0], track_distance(pose)
    upd = imu[np.r_[True, np.any(np.diff(imu[:, 1:], axis=0) != 0, axis=1)]]   # genuine IMU updates
    s_upd = np.interp(upd[:, 0], t, s)
    v_ref = float(meta["target_speed_m_s"])
    stuck = bool(meta.get("stuck"))
    path = meta.get("path") or {}
    ref_line = np.array(path["waypoints_ned"] if path.get("waypoints_ned")
                        else [route["start_ne_planned"], route["end_ne_planned"]], float)
    roll, pitch = roll_pitch_deg(pose[:, 4:8])
    xte = distance_to_polyline(pose[:, 1:3], ref_line)
    v1 = moving_speed(t, s)
    ctl_file = cap / "Husky1/control.txt"
    ctl = np.loadtxt(ctl_file, ndmin=2) if ctl_file.exists() else None
    ci = {c: i for i, c in enumerate(CONTROL_COLS)}
    yaw = np.array([math.atan2(2 * (w * z + x * y), 1 - 2 * (y * y + z * z)) for w, x, y, z in pose[:, 4:8]])
    scans = lidar_scan_outcomes(cap / "Husky1", t, pose[:, 1:3], yaw) if (cap / "Husky1/lidar").exists() else None
    kappa_v = polyline_curvature(ref_line)
    pw = read_power(cap / "Husky1")
    v_reach = min(v_ref, GOVERNOR_M_S)
    zpos = pose[:, 3]
    seen = set()
    wins = windows_from_track(t, s, window_m, stuck)
    name = cap.name.split("_", 2)[2].removesuffix("_capture")
    rows = []
    for k, w in enumerate(wins):
        dt = w["t1"] - w["t0"]
        v_real = (w["b"] - w["a"]) / dt if dt > 0 else float("nan")
        pts = [float(np.interp(x, s, pose[:, c])) for x in (w["a"], (w["a"] + w["b"]) / 2, w["b"]) for c in (1, 2)]
        regions = [region_of(pts[i], pts[i + 1], layout) if layout.get("strips") else "bare" for i in (0, 2, 4)]
        st = segment_stats(upd, s_upd, w["a"], w["b"] + (1e-6 if w["phase"] == "stall" else 0.0))
        ku = (s_upd >= w["a"]) & (s_upd < w["b"] + (1e-6 if w["phase"] == "stall" else 0.0))
        wn = np.hypot(upd[ku, 4], upd[ku, 5])
        kp = (t >= w["t0"]) & (t <= w["t1"])
        r_w, p_w, x_w, v_w = roll[kp], pitch[kp], xte[kp], v1[kp]
        c_w = ctl[(ctl[:, 0] >= w["t0"]) & (ctl[:, 0] <= w["t1"])] if ctl is not None else None
        d_w, new_cells = None, None
        if scans is not None:
            sw = [sc for sc in scans if w["t0"] <= sc[0] <= w["t1"]]
            dm = [sc[1] for sc in sw if not math.isnan(sc[1])]
            d_w = round(min(dm), 3) if dm else None
            before = len(seen)
            for sc in sw:
                seen |= sc[2]
            new_cells = len(seen) - before
        rows.append({
            "drive": name, "layout_seed": route.get("layout_seed"), "mode": meta.get("drive_mode"),
            "path": path.get("path_name"), "k": k, "phase": w["phase"], "a_m": round(w["a"], 3), "b_m": round(w["b"], 3),
            "t0": round(w["t0"], 3), "t1": round(w["t1"], 3), "dt_s": round(dt, 3), "v_ref": v_ref,
            "v_real": round(v_real, 4), "dv": round(v_ref - v_real, 4), "ratio": round(v_real / v_ref, 4),
            "v_min_1s": round(float(v_w.min()), 4) if len(v_w) else None,
            "v_sd_1s": round(float(v_w.std()), 4) if len(v_w) else None,
            "surface": surface_of(regions), "n_mid": round(pts[2], 2), "e_mid": round(pts[3], 2),
            "Mz": st.get("Mz"), "n_imu": st["n"],
            "Momega": round(float(wn.mean()), 5) if len(wn) else None,
            "w_peak": round(float(wn.max()), 5) if len(wn) else None,
            "roll_max_abs": round(float(np.abs(r_w).max()), 3) if len(r_w) else None,
            "pitch_max_abs": round(float(np.abs(p_w).max()), 3) if len(p_w) else None,
            "roll_range": round(float(np.ptp(r_w)), 3) if len(r_w) else None,
            "pitch_range": round(float(np.ptp(p_w)), 3) if len(p_w) else None,
            "tilt_max": round(float(max(np.abs(r_w).max(), np.abs(p_w).max())), 3) if len(r_w) else None,
            "xte_mean": round(float(x_w.mean()), 3) if len(x_w) else None,
            "xte_max": round(float(x_w.max()), 3) if len(x_w) else None,
            "throttle_mean": round(float(c_w[:, ci["throttle"]].mean()), 4) if c_w is not None and len(c_w) else None,
            "brake_mean": round(float(c_w[:, ci["brake"]].mean()), 4) if c_w is not None and len(c_w) else None,
            "collisions": int(c_w[:, ci["new_collision"]].sum()) if c_w is not None else None,
            "d_min": d_w,
            "area_new_m2": round(new_cells * LIDAR_CELL_M ** 2, 2) if new_cells is not None else None,
            "n_pose": int(kp.sum()), "note": st.get("note")})
        r = rows[-1]
        za, zb = (float(np.interp(x, s, zpos)) for x in (w["a"], w["b"]))
        ks = window_ref_curvature(ref_line, kappa_v, pose[kp, 1:3])
        kd = heading_curvature(yaw[kp], s[kp])
        e_sh = energy_between(pw, "Ess_sum", w["t0"], w["t1"]) if pw is not None else None
        e_tr = energy_between(pw, "Etr_sum", w["t0"], w["t1"]) if pw is not None else None
        r.update({
            "v_ref_reach": v_reach, "ratio_reach": round(v_real / v_reach, 4),
            "kappa_ref": round(ks, 4) if ks is not None else None,
            "kappa_drv": round(kd, 4) if kd is not None else None,
            "grade_deg": round(math.degrees(math.atan2(-(zb - za), w["b"] - w["a"])), 3) if w["b"] > w["a"] else None,
            "pitch_mean": round(float(p_w.mean()), 3) if len(p_w) else None,
            "E_shaft_ss_J": round(e_sh, 3) if e_sh is not None else None,
            "E_trac_ss_J": round(e_tr, 3) if e_tr is not None else None,
            "e_shaft_ss_J_m": round(e_sh / (w["b"] - w["a"]), 3) if e_sh is not None and w["b"] > w["a"] else None,
            "P_shaft_ss_W": round(e_sh / dt, 3) if e_sh is not None and dt > 0 else None,
            "energy_status": ENERGY_STATUS if e_sh is not None else None})
        r["flags"] = window_flags(r)
    drive = {"drive": name, "capture": str(cap.relative_to(REPO)) if cap.is_relative_to(REPO) else str(cap),
             "layout_seed": route.get("layout_seed"), "mode": meta.get("drive_mode"), "path": path.get("path_name"),
             "v_ref": v_ref, "stuck": meta.get("stuck"),
             "completed": (not stuck) and bool(path.get("completed", True)),
             "n_windows": len(rows), "n_cruise": sum(r["phase"] == "cruise" for r in rows),
             "brake_kp": meta.get("brake_kp", 0.0), "control_log": ctl is not None,
             "collisions_total": int(ctl[:, ci["new_collision"]].sum()) if ctl is not None else None,
             "speed_control": meta.get("speed_control", "pi"), "fixed_throttle": meta.get("fixed_throttle"),
             "lidar_scans": len(scans) if scans is not None else None,
             "d_min_m": (round(min(x[1] for x in scans if not math.isnan(x[1])), 3)
                         if scans and any(not math.isnan(x[1]) for x in scans) else None),
             "area_m2": (round(len(set().union(*[x[2] for x in scans])) * LIDAR_CELL_M ** 2, 2) if scans else None)}
    drive.update({k: round(v, 3) for k, v in drive_summary(t, s, wins, v_ref, stuck).items()})
    cr = [r for r in rows if r["phase"] == "cruise"]
    drive.update({
        "ratio_cruise_mean": round(float(np.mean([r["ratio"] for r in cr])), 4) if cr else None,
        "ratio_min": round(float(min(r["ratio"] for r in rows)), 4) if rows else None,
        "tilt_max": round(float(max(np.abs(roll).max(), np.abs(pitch).max())), 3),
        "xte_max": round(float(xte[(t >= wins[0]["t0"]) & (t <= wins[-1]["t1"])].max()), 3) if wins else None,
        "Mz_x_m": round(float(sum(r["Mz"] * (r["b_m"] - r["a_m"]) for r in rows if r["Mz"] is not None)), 3)})
    e_tot = (energy_between(pw, "Ess_sum", wins[0]["t0"], wins[-1]["t1"]) if pw is not None and wins else None)
    et_tot = (energy_between(pw, "Etr_sum", wins[0]["t0"], wins[-1]["t1"]) if pw is not None and wins else None)
    drive.update({
        "v_ref_reach": v_reach, "kappa_ref_max": round(float(kappa_v.max()), 4),
        "E_shaft_ss_J": round(e_tot, 2) if e_tot is not None else None,
        "E_trac_ss_J": round(et_tot, 2) if et_tot is not None else None,
        "energy_status": ENERGY_STATUS if e_tot is not None else None,
        "n_flagged": sum(bool(r["flags"]) for r in rows),
        "flag_counts": ";".join(f"{k}={sum(k in r['flags'].split(';') for r in rows)}"
                                for k in ("slow", "stopped", "stall", "turning", "steep", "collision")
                                if any(k in r["flags"].split(";") for r in rows))})
    return rows, drive


def read_manifests(paths):
    """{capture path: manifest fields} from capture-wrapper manifest.jsonl files (common.sh run_tt format)."""
    out = {}
    for p in paths:
        for line in Path(p).read_text().splitlines():
            if line.strip():
                d = json.loads(line)
                out[str((REPO / d["capture"]).resolve())] = {k: v for k, v in d.items() if k != "capture"}
    return out


def write_csv(path, rows):
    keys = list(rows[0].keys())
    for r in rows[1:]:
        keys += [k for k in r if k not in keys]
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)


def summary_markdown(by_surface, n_drives, reference):
    lines = [f"# Outcome labels per surface — cruise windows, {n_drives} drives", "",
             "Mean over cruise windows [95 % cluster bootstrap by drive]; difference against "
             f"{reference} from the same resamples.", ""]
    for var, res in by_surface.items():
        lines += [f"## {var}", "", f"| surface | windows (drives) | mean [95 % CI] | minus {reference} [95 % CI] |",
                  "|---|---|---|---|"]
        for sname, r in res.items():
            if r["mean"] is None:
                continue
            m = f"{r['mean']:.4g} [{r['ci95'][0]:.4g}, {r['ci95'][1]:.4g}]"
            d = r.get(f"minus_{reference}")
            dd = f"{d['diff']:+.4g} [{d['ci95'][0]:+.4g}, {d['ci95'][1]:+.4g}]" if d and d["diff"] is not None else "—"
            lines.append(f"| {sname} | {r['n_windows']} ({r['n_drives']}) | {m} | {dd} |")
        lines.append("")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("captures", type=Path, nargs="*")
    ap.add_argument("--manifest", type=Path, action="append", default=[],
                    help="capture-wrapper manifest.jsonl; its captures are added and its fields copied (m_*)")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--window-m", type=float, default=2.5)
    ap.add_argument("--summary", action="store_true", help="per-surface cluster-bootstrap summary of cruise windows")
    ap.add_argument("--reference-surface", default="smooth")
    ap.add_argument("--n-boot", type=int, default=5000)
    add_overwrite_argument(ap)
    a = ap.parse_args()
    guard_outputs([a.out], overwrite=a.overwrite)
    man = read_manifests(a.manifest)
    caps = sorted({c.resolve() for c in a.captures} | {Path(c) for c in man})
    if not caps:
        ap.error("give capture folders and/or --manifest")
    all_rows, drives, skipped = [], [], []
    for cap in caps:
        if not (cap / "route.json").exists() or not (cap / "metadata.json").exists():
            skipped.append({"capture": str(cap), "reason": "no route.json or metadata.json (not a route capture)"})
            print(f"SKIPPED {cap.name}: {skipped[-1]['reason']}")
            continue
        rows, drive = analyze_capture(cap, a.window_m)
        if not rows:
            skipped.append({"capture": str(cap), "reason": f"driven < {a.window_m} m: no window"})
            print(f"SKIPPED {cap.name}: {skipped[-1]['reason']}")
            continue
        drive.update({f"m_{k}": v for k, v in man.get(str(cap), {}).items()})
        all_rows += rows
        drives.append(drive)
        print(f"{drive['drive']}: L {drive['L_m']:.1f} m, T {drive['T_s']:.1f} s (nominal {drive['T_nominal_s']:.1f}), "
              f"cruise ratio {drive['ratio_cruise_mean']}, tilt max {drive['tilt_max']:.1f} deg, "
              f"{'STUCK' if drive['stuck'] else 'completed' if drive['completed'] else 'NOT completed'}")
    a.out.mkdir(parents=True, exist_ok=True)
    write_csv(a.out / "segments.csv", all_rows)
    write_csv(a.out / "drives.csv", drives)
    method = {"window_m": a.window_m, "motion_m": MOTION_M, "min_tail_m": MIN_TAIL_M, "band_hz": [1.0, 15.0],
              "script": "scripts/trajectory_outcomes.py", "speed_gates": "none (slow and stalled windows kept)",
              "governor_m_s": GOVERNOR_M_S, "flags": {"slow_ratio_reach_below": SLOW_RATIO, "stopped_v_below": STOP_V,
                                                     "turning_kappa_drv_at_least": TURN_KAPPA,
                                                     "steep_grade_deg_at_least": STEEP_DEG},
              "energy": "per-substep wheel counters Ess_*/Etr_* of Husky1/power.txt, status " + ENERGY_STATUS}
    (a.out / "outcomes.json").write_text(json.dumps({"method": method, "drives": drives, "skipped": skipped, "windows": all_rows}, indent=1))
    if a.summary:
        cruise = [r for r in all_rows if r["phase"] == "cruise"]
        surfaces = sorted({r["surface"] for r in cruise})
        by_surface = {v: cluster_bootstrap(cruise, v, surfaces, a.reference_surface, a.n_boot) for v in SUMMARY_VARS}
        (a.out / "by_surface.json").write_text(json.dumps({"method": method, "n_drives": len(drives),
                                                           "n_boot": a.n_boot, "by_surface": by_surface}, indent=1))
        (a.out / "OUTCOMES.md").write_text(summary_markdown(by_surface, len(drives), a.reference_surface))
    print(f"wrote {a.out}")


if __name__ == "__main__":
    main()
