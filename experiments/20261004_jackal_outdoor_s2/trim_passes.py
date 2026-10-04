#!/usr/bin/env python3
"""Trim logged passes to the straight moving part (drop first/last 1 m) using wheel odometry; per-pass summary."""
import csv, json, math
import numpy as np
def load(f):
    r = list(csv.reader(open(f))); return r[0], np.array([[float(x) if x not in ('', 'nan') else np.nan for x in row] for row in r[1:]])
import sys
LD = sys.argv[1] if len(sys.argv) > 1 else 'light'
_, od = load(f'{LD}/odom.csv'); _, pw = load(f'{LD}/power.csv'); _, cm = load(f'{LD}/cmd.csv'); _, im = load(f'{LD}/imu.csv'); _, gp = load(f'{LD}/gps.csv')
t, x, y, yaw, vx = od[:, 0], od[:, 1], od[:, 2], od[:, 3], od[:, 4]
s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(y)))])
log = list(csv.DictReader(open('passes_log.csv')))
rows, summ = [], []
for p in log:
    t0 = float(p['t_start']); t1 = float(p['t_end']) if p['t_end'] else t[-1]
    m = (t >= t0) & (t <= t1) & (np.abs(vx) > 0.1)
    if m.sum() < 20: summ.append(dict(pass_=p['pass'], note='no movement in window')); continue
    i = np.where(m)[0]
    # longest contiguous run moving (>0.2 m/s) within 15 deg of the window's median heading (drops turn-arounds)
    hdw = np.unwrap(yaw[i]); med = np.median(hdw)
    ok = (np.abs(hdw - med) < np.radians(15)) & (np.abs(vx[i]) > 0.2)
    best, cur, bs = (0, -1), None, 0
    for j, g in enumerate(ok):
        if g and cur is None: cur = j
        if (not g or j == len(ok) - 1) and cur is not None:
            e = j if g else j - 1
            if e - cur > best[1] - best[0]: best = (cur, e)
            cur = None
    if best[1] - best[0] < 20: summ.append(dict(pass_=p['pass'], note='no straight run >= 2 s')); continue
    a, b = i[best[0]], i[best[1]]
    if s[b] - s[a] < 5: summ.append(dict(pass_=p['pass'], note=f'straight run only {s[b]-s[a]:.1f} m; excluded')); continue
    # drop first and last 1 m of travel
    ta = t[a:b + 1][np.searchsorted(s[a:b + 1], s[a] + 1.0)]; tb = t[a:b + 1][np.searchsorted(s[a:b + 1], s[b] - 1.0) - 1]
    k = (t >= ta) & (t <= tb); L = float(s[k][-1] - s[k][0]); disp = float(math.hypot(x[k][-1] - x[k][0], y[k][-1] - y[k][0]))
    v = np.abs(vx[k]); hd = np.degrees(np.unwrap(yaw[k]))
    pk = (pw[:, 0] >= ta) & (pw[:, 0] <= tb); ck = (cm[:, 0] >= ta) & (cm[:, 0] <= tb); ik = (im[:, 0] >= ta) & (im[:, 0] <= tb); gk = (gp[:, 0] >= ta) & (gp[:, 0] <= tb)
    P = pw[pk, 1] * pw[pk, 2]
    rows.append([p['pass'], f'{ta:.3f}', f'{tb:.3f}', p['surface'], p['direction']])
    summ.append(dict(pass_=p['pass'], surface=p['surface'], direction=p['direction'], utc_start=str(np.datetime64(int(ta * 1e3), 'ms')), dur_s=round(tb - ta, 1),
        odom_path_m=round(L, 1), odom_disp_m=round(disp, 1), v_mean=round(float(v.mean()), 3), v_cv=round(float(v.std() / v.mean()), 3),
        heading_range_deg=round(float(hd.max() - hd.min()), 1), v_ref_mean=round(float(np.abs(cm[ck, 1]).mean()), 3) if ck.any() else None,
        battery_P_mean_W=round(float(P.mean()), 1) if pk.any() else None, energy_batt_J=round(float(P.mean() * (tb - ta)), 0) if pk.any() else None,
        max_abs_roll_deg=round(float(np.abs(im[ik, 1]).max()), 1), max_abs_pitch_deg=round(float(np.abs(im[ik, 2]).max()), 1),
        gps_fixes=int(gk.sum()), gps_status_ok=int((gp[gk, 1] >= 0).sum())))
idle = []
for a_, b_ in ((1791151222.58, 1791151413.0),):
    pk = (pw[:, 0] >= a_) & (pw[:, 0] <= b_); vk = (t >= a_) & (t <= b_)
    idle.append(dict(window='start', t0=a_, t1=b_, moving_frac=round(float((np.abs(vx[vk]) > 0.05).mean()), 3), P_mean_W=round(float((pw[pk, 1] * pw[pk, 2]).mean()), 1)))
# parked stretches (>= 20 s, |v| < 0.02) after the last full pass: candidate end idle
pv = np.abs(vx) < 0.02; st = None
for j in range(len(t)):
    if pv[j] and st is None: st = j
    if (not pv[j] or j == len(t) - 1) and st is not None:
        e = j
        if t[e] - t[st] >= 20 and t[st] > 1791151913:
            pk = (pw[:, 0] >= t[st]) & (pw[:, 0] <= t[e])
            idle.append(dict(window='parked_after_P3', utc=str(np.datetime64(int(t[st] * 1e3), 'ms')), t0=round(float(t[st]), 2), t1=round(float(t[e]), 2), dur_s=round(float(t[e] - t[st]), 1), P_mean_W=round(float((pw[pk, 1] * pw[pk, 2]).mean()), 1)))
        st = None
with open('passes.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['pass', 't_start', 't_end', 'surface', 'direction']); w.writerows(rows)
json.dump(dict(passes=summ, idle=idle, battery_V_start_end=[round(float(pw[0, 1]), 2), round(float(pw[-1, 1]), 2)], total_odom_m=round(float(s[-1]), 1)), open('pass_summary.json', 'w'), indent=1)
print(json.dumps(dict(passes=summ, idle=idle, battery_V_start_end=[round(float(pw[0, 1]), 2), round(float(pw[-1, 1]), 2)], total_odom_m=round(float(s[-1]), 1)), indent=1))
