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
Per drive: driven length L, time T from motion start to the stop (to the last pose when stuck), nominal time
L / v_ref, time lost T - nominal, time lost inside cruise windows, completed / stuck.

No speed gates: slow, stalled and accelerating windows are kept and flagged. The dataset label gates
(ml/aerial_features/pipeline.py: 0.3-1.5 m/s, <= 15 % speed change, yaw rate) are deliberately not applied.

--summary adds per-surface means of the cruise windows with a 95 % cluster bootstrap by drive, and differences
against --reference-surface (default smooth) from the same resamples.

Inputs : capture folders (Husky1/pose_world_frame.txt, Husky1/imu.txt, metadata.json, route.json with the layout path).
Outputs: <out>/segments.csv, <out>/drives.csv, <out>/outcomes.json; with --summary also <out>/by_surface.json and
         <out>/OUTCOMES.md.
Interpreter: /home/holetown/hercules_ws/herculesvenv/bin/python (check_capture imports the AirSim client module; no
         simulator connection is opened). The pure functions import without it (scripts/tests use /usr/bin/python3).
Example:
  trajectory_outcomes.py experiments/20261001_*_bev_tt*_capture --out results/X/bev --summary
"""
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
    seen = set()
    wins = windows_from_track(t, s, window_m, stuck)
    name = cap.name.split("_", 2)[2].removesuffix("_capture")
    rows = []
    for k, w in enumerate(wins):
        dt = w["t1"] - w["t0"]
        v_real = (w["b"] - w["a"]) / dt if dt > 0 else float("nan")
        pts = [float(np.interp(x, s, pose[:, c])) for x in (w["a"], (w["a"] + w["b"]) / 2, w["b"]) for c in (1, 2)]
        regions = [region_of(pts[i], pts[i + 1], layout) for i in (0, 2, 4)]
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
    return rows, drive


def write_csv(path, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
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
    ap.add_argument("captures", type=Path, nargs="+")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--window-m", type=float, default=2.5)
    ap.add_argument("--summary", action="store_true", help="per-surface cluster-bootstrap summary of cruise windows")
    ap.add_argument("--reference-surface", default="smooth")
    ap.add_argument("--n-boot", type=int, default=5000)
    a = ap.parse_args()
    all_rows, drives = [], []
    for cap in sorted(c.resolve() for c in a.captures):
        rows, drive = analyze_capture(cap, a.window_m)
        all_rows += rows
        drives.append(drive)
        print(f"{drive['drive']}: L {drive['L_m']:.1f} m, T {drive['T_s']:.1f} s (nominal {drive['T_nominal_s']:.1f}), "
              f"cruise ratio {drive['ratio_cruise_mean']}, tilt max {drive['tilt_max']:.1f} deg, "
              f"{'STUCK' if drive['stuck'] else 'completed' if drive['completed'] else 'NOT completed'}")
    a.out.mkdir(parents=True, exist_ok=True)
    write_csv(a.out / "segments.csv", all_rows)
    write_csv(a.out / "drives.csv", drives)
    method = {"window_m": a.window_m, "motion_m": MOTION_M, "min_tail_m": MIN_TAIL_M, "band_hz": [1.0, 15.0],
              "script": "scripts/trajectory_outcomes.py", "speed_gates": "none (slow and stalled windows kept)"}
    (a.out / "outcomes.json").write_text(json.dumps({"method": method, "drives": drives, "windows": all_rows}, indent=1))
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
