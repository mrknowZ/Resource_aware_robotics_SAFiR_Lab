#!/usr/bin/env python3
"""Fit and validate the Jackal J100 battery-model parameters on the two real field sessions (offline, numpy only).

Run from the repository root:
    /home/holetown/ros2_env/bin/python3 results/20261006_battery_model/fit_battery_jackal.py

Inputs (read-only):
  raw tables   datasets/field/20260926_jackal_outdoor_s1/clean_v1/tables/*.csv.gz
               datasets/field/20261004_jackal_outdoor_s2/20261004T215917Z_j100_0751_s2_grass_gravel_clean_v1/tables/
  segment labels (git branch field/jackal-s1-s2-labels-20261004, read with `git show`, no checkout)
               results/20261004_jackal_s1_s2_labels/{s1_asphalt,s2_grass}_segment_2p5m.csv and *_meta.json
Outputs (this folder): fit_results.json, validation_segments.csv, validation_voltage.csv
"""
import csv
import gzip
import io
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from ml.energy.battery import Battery, BatteryParams  # noqa: E402

OUT = Path(__file__).resolve().parent
BRANCH = 'field/jackal-s1-s2-labels-20261004'
LBL = 'results/20261004_jackal_s1_s2_labels'
SESS = {
    's1': dict(name='s1_asphalt',
               tables='datasets/field/20260926_jackal_outdoor_s1/clean_v1/tables'),
    's2': dict(name='s2_grass',
               tables='datasets/field/20261004_jackal_outdoor_s2/'
                      '20261004T215917Z_j100_0751_s2_grass_gravel_clean_v1/tables'),
}
G = 9.81
MASS_KG = (17.0, 25.0)   # 17 kg = brochure base mass (via ELECTRICAL_MODEL.md); 25 kg = PLACEHOLDER with payload
RNG = np.random.default_rng(20261006)


def trapz(y, x):
    return float(np.sum(0.5 * (y[1:] + y[:-1]) * np.diff(x)))


def read_gz(path, cols):
    with gzip.open(ROOT / path, 'rt') as fh:
        r = csv.reader(fh)
        h = next(r)
        idx = [h.index(c) for c in cols]
        rows = [[float(x[i]) if x[i] not in ('', 'True', 'False') else np.nan for i in idx] for x in r]
    a = np.array(rows)
    o = {c: a[:, j] for j, c in enumerate(cols)}
    order = np.argsort(o['t'])
    return {c: v[order] for c, v in o.items()}


def git_show(path):
    return subprocess.run(['git', 'show', f'{BRANCH}:{path}'], cwd=ROOT, check=True, capture_output=True,
                          text=True).stdout


def read_segments(name):
    rows = list(csv.DictReader(io.StringIO(git_show(f'{LBL}/{name}_segment_2p5m.csv'))))
    num = ['t_start', 't_end', 'T_s', 'E_batt_J', 'E_batt_drive_J', 'E_motor_J', 'v_wheel', 'pitch_mean_deg',
           'flag_slow', 'flag_turning', 'flag_short', 'length_m']
    seg = {k: np.array([float(r[k]) for r in rows]) for k in num}
    for k in ('kind', 'run', 'direction'):
        seg[k] = np.array([r[k] for r in rows])
    return seg


def window_integral(t, y, ta, tb):
    """Trapezoid of linearly interpolated y over [ta, tb] (same convention as the label builder)."""
    m = (t > ta) & (t < tb)
    tt = np.concatenate([[ta], t[m], [tb]])
    return trapz(np.interp(tt, t, y), tt)


def lsq(X, y):
    c, *_ = np.linalg.lstsq(X, y, rcond=None)
    r = y - X @ c
    return c, float(1 - r.var() / y.var()) if y.var() > 0 else float('nan')


def metrics(pred, true):
    e = pred - true
    return dict(n=int(len(e)), MAE_J=round(float(np.mean(np.abs(e))), 2), RMSE_J=round(float(np.sqrt(np.mean(e ** 2))), 2),
                bias_J=round(float(np.mean(e)), 2), MAPE_pct=round(float(100 * np.mean(np.abs(e) / np.abs(true))), 2))


def load(key):
    s = SESS[key]
    tb = s['tables']
    bms = read_gz(f'{tb}/platform__bms__state.csv.gz', ['t', 'voltage', 'current', 'charge', 'percentage'])
    pw = read_gz(f'{tb}/platform__mcu__status__power.csv.gz',
                 ['t', 'measured_voltages.0'] + [f'measured_currents.{i}' for i in range(4)])
    fb = read_gz(f'{tb}/platform__motors__feedback.csv.gz',
                 ['t'] + [f'drivers.{i}.{c}' for i in (0, 1) for c in ('current', 'duty_cycle', 'measured_velocity')])
    meta = json.loads(git_show(f"{LBL}/{s['name']}_meta.json"))
    return dict(bms=bms, pw=pw, fb=fb, meta=meta, seg=read_segments(s['name']))


def fit_session(key, d):
    bms, pw, fb, meta = d['bms'], d['pw'], d['fb'], d['meta']
    out = {}
    t, V, I = bms['t'], bms['voltage'], bms['current']
    # -- 1. signal identities ----------------------------------------------------------------------------------
    I_sum = pw['measured_currents.1'] + pw['measured_currents.2'] + pw['measured_currents.3']
    bridge = fb['drivers.0.current'] + fb['drivers.1.current']
    j = np.clip(np.searchsorted(fb['t'], pw['t']), 1, len(fb['t']) - 1)
    j = j - ((pw['t'] - fb['t'][j - 1]) < (fb['t'][j] - pw['t']))
    d2 = pw['measured_currents.2'] - bridge[j]
    out['identity'] = dict(
        mcu_total_minus_sum_of_rails_max_abs_A=float(np.max(np.abs(pw['measured_currents.0'] - I_sum))),
        drive_rail_minus_sum_of_driver_currents_A=dict(median=float(np.median(d2)), p5=float(np.percentile(d2, 5)),
                                                       p95=float(np.percentile(d2, 95)),
                                                       frac_exact_lt_1mA=float(np.mean(np.abs(d2) < 1e-3))),
        driver_bridge_current_min_A=float(np.min(np.r_[fb['drivers.0.current'], fb['drivers.1.current']])),
    )
    # -- 2. BMS charge vs coulomb count ---------------------------------------------------------------------------
    ah_int = trapz(I, t) / 3600
    out['bms_charge'] = dict(coulomb_count_Ah=round(ah_int, 4), bms_charge_drop_Ah=round(float(bms['charge'][0] - bms['charge'][-1]), 4),
                             ratio_bms_over_coulomb=round(float((bms['charge'][0] - bms['charge'][-1]) / ah_int), 3),
                             percentage_start=round(float(bms['percentage'][0]), 4),
                             percentage_end=round(float(bms['percentage'][-1]), 4),
                             percentage_monotone=bool(np.all(np.diff(bms['percentage']) <= 1e-6)),
                             design_capacity_Ah=12.8, duration_s=round(float(t[-1] - t[0]), 1))
    # -- 3. internal resistance -------------------------------------------------------------------------------------
    dV, dI, ok = np.diff(V), np.diff(I), np.diff(t) < 1.5
    rr = {}
    for thr in (0.0, 0.5, 1.0):
        m = ok & (np.abs(dI) > thr)
        rr[f'dI_gt_{thr}'] = dict(n=int(m.sum()), R_ohm=round(float(-np.sum(dV[m] * dI[m]) / np.sum(dI[m] ** 2)), 4),
                                  corr=round(float(np.corrcoef(dI[m], dV[m])[0, 1]), 3))
    # block bootstrap (60-sample blocks) of the thr=0.5 estimate
    m = ok & (np.abs(dI) > 0.5)
    idx = np.arange(len(dV))
    blocks = [idx[b:b + 60] for b in range(0, len(idx), 60)]
    bs = []
    for _ in range(1000):
        sel = np.concatenate([blocks[k] for k in RNG.integers(0, len(blocks), len(blocks))])
        sel = sel[m[sel]]
        bs.append(-np.sum(dV[sel] * dI[sel]) / np.sum(dI[sel] ** 2))
    rr['dI_gt_0.5']['ci95'] = [round(float(np.percentile(bs, 2.5)), 4), round(float(np.percentile(bs, 97.5)), 4)]
    c, r2 = lsq(np.c_[np.ones_like(t), (t - t[0]) / 3600, I], V)
    rr['level_fit_V_eq_a_plus_b_h_minus_R_I'] = dict(R_ohm=round(float(-c[2]), 4), R2=round(r2, 4))
    out['r_int'] = rr
    R = rr['dI_gt_0.5']['R_ohm']
    # -- 4. OCV slope vs coulombs --------------------------------------------------------------------------------
    ah = np.concatenate([[0.0], np.cumsum(0.5 * (I[1:] + I[:-1]) * np.diff(t))]) / 3600
    ocv = V + R * I
    c, r2 = lsq(np.c_[np.ones_like(ah), ah], ocv)
    out['ocv'] = dict(ocv0_V=round(float(c[0]), 3), slope_V_per_Ah=round(float(-c[1]), 4), R2=round(r2, 3),
                      ocv_start_V=round(float(np.median(ocv[:60])), 3), ocv_end_V=round(float(np.median(ocv[-60:])), 3),
                      Ah_drawn=round(float(ah[-1]), 4), bms_pct_start=round(float(bms['percentage'][0]), 4))
    # -- 5. idle and rest-of-robot load ----------------------------------------------------------------------------
    P = pw['measured_voltages.0'] * pw['measured_currents.0']
    win = []
    for w in meta['idle_windows']:
        mm = (pw['t'] >= w['t0']) & (pw['t'] <= w['t1'])
        win.append((int(mm.sum()), float(P[mm].mean())))
    p_idle = float(np.average([p for _, p in win], weights=[n for n, _ in win]))
    wheel = np.abs(np.interp(pw['t'], fb['t'], fb['drivers.0.measured_velocity']))
    mv = wheel > 2.0
    Vp = pw['measured_voltages.0']
    out['idle'] = dict(P_idle_W=round(p_idle, 2), P_idle_label_meta_W=meta['P_idle_W'],
                       windows=[dict(n=n, P_W=round(p, 2)) for n, p in win],
                       rest_power_parked_median_W=round(float(np.median((Vp * (pw['measured_currents.1'] + pw['measured_currents.3']))[wheel < 0.01])), 2),
                       rest_power_moving_median_W=round(float(np.median((Vp * (pw['measured_currents.1'] + pw['measured_currents.3']))[mv])), 2),
                       drive_rail_parked_median_W=round(float(np.median((Vp * pw['measured_currents.2'])[wheel < 0.01])), 2),
                       P_batt_moving_mean_W=round(float(P[mv].mean()), 2))
    out['_series'] = dict(t=t, V=V, I=I, R=R, slope=out['ocv']['slope_V_per_Ah'], p_idle=p_idle, P_pw=P, t_pw=pw['t'])
    return out


def recompute_segments(d, seg):
    pw, fb = d['pw'], d['fb']
    P = pw['measured_voltages.0'] * pw['measured_currents.0']
    Vb = np.interp(fb['t'], pw['t'], pw['measured_voltages.0'])
    Pm = Vb * (fb['drivers.0.current'] + fb['drivers.1.current'])
    eb = np.array([window_integral(pw['t'], P, a, b) for a, b in zip(seg['t_start'], seg['t_end'])])
    em = np.array([window_integral(fb['t'], Pm, a, b) for a, b in zip(seg['t_start'], seg['t_end'])])
    return eb, em


def slope_efficiency(seg, p_idle):
    """eta from the grass up/down slope: P_drive = a + (m/eta) * g * v * sin(theta_up), theta_up = -pitch (ROS)."""
    m = (seg['kind'] == 'pass') & (seg['flag_slow'] == 0) & (seg['flag_turning'] == 0) & (seg['flag_short'] == 0)
    th = -np.radians(seg['pitch_mean_deg'][m])
    X = G * seg['v_wheel'][m] * np.sin(th)
    runs = seg['run'][m]
    res = {}
    for lab, y in (('motor_bridge', seg['E_motor_J'][m] / seg['T_s'][m]),
                   ('battery_minus_idle', (seg['E_batt_J'][m] - p_idle * seg['T_s'][m]) / seg['T_s'][m])):
        c, r2 = lsq(np.c_[np.ones_like(X), X], y)
        ur = np.unique(runs)
        bs = []
        for _ in range(2000):
            pick = RNG.choice(ur, len(ur))
            sel = np.concatenate([np.where(runs == u)[0] for u in pick])
            if np.ptp(X[sel]) < 1e-6:
                continue
            bs.append(lsq(np.c_[np.ones(len(sel)), X[sel]], y[sel])[0][1])
        ci = [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]
        res[lab] = dict(n_segments=int(m.sum()), n_passes=int(len(ur)), intercept_W=round(float(c[0]), 2),
                        slope_kg_over_eta=round(float(c[1]), 2), slope_ci95_pass_bootstrap=[round(v, 2) for v in ci],
                        R2=round(r2, 3),
                        eta_at_mass={f'{mk:.0f}kg': round(mk / float(c[1]), 3) for mk in MASS_KG},
                        eta_range_from_ci={f'{mk:.0f}kg': [round(mk / ci[1], 3), round(mk / ci[0], 3) if ci[0] > 0 else None]
                                           for mk in MASS_KG})
    res['grade_deg_range'] = [round(float(np.degrees(th.min())), 2), round(float(np.degrees(th.max())), 2)]
    return res


def energy_loso(fits, data):
    rows, table = [], {}
    for train, test in (('s1', 's2'), ('s2', 's1')):
        st, se = data[train]['seg'], data[test]['seg']
        pi_tr, pi_te = fits[train]['idle']['P_idle_W'], fits[test]['idle']['P_idle_W']
        mtr = (st['flag_slow'] == 0) & (st['flag_turning'] == 0) & (st['flag_short'] == 0)
        mte = (se['flag_slow'] == 0) & (se['flag_turning'] == 0) & (se['flag_short'] == 0)
        # train-only parameters
        e_mean = float(st['E_batt_J'][mtr].mean())
        p_mean = float((st['E_batt_J'][mtr] / st['T_s'][mtr]).mean())
        y = st['E_batt_J'][mtr] - pi_tr * st['T_s'][mtr]
        inv_eta = float(np.sum(y * st['E_motor_J'][mtr]) / np.sum(st['E_motor_J'][mtr] ** 2))
        T, Em, Eb = se['T_s'], se['E_motor_J'], se['E_batt_J']
        preds = {
            'B0_const_energy_per_segment': np.full_like(T, e_mean),
            'B1_idle_only_Pidle_train_x_T': pi_tr * T,
            'B2_const_mean_power_train_x_T': p_mean * T,
            'M1_Pidle_train_T_plus_Emotor_over_eta_train': pi_tr * T + inv_eta * Em,
            'M1c_Pidle_TEST_idle_windows_T_plus_Emotor_over_eta_train': pi_te * T + inv_eta * Em,
        }
        key = f'train_{train}_test_{test}'
        table[key] = dict(eta_identity_fit=round(1 / inv_eta, 4), P_idle_train_W=pi_tr, P_idle_test_W=pi_te,
                          segments={}, passes={})
        passes = [r for r in np.unique(se['run'][se['kind'] == 'pass'])]
        for name, pr in preds.items():
            table[key]['segments'][name] = metrics(pr[mte], Eb[mte])
            pt = np.array([Eb[(se['run'] == r) & (se['kind'] == 'pass')].sum() for r in passes])
            pp = np.array([pr[(se['run'] == r) & (se['kind'] == 'pass')].sum() for r in passes])
            table[key]['passes'][name] = dict(metrics(pp, pt), per_pass_err_pct={r: round(float(100 * (a - b) / b), 1)
                                                                                   for r, a, b in zip(passes, pp, pt)})
            for k in np.where(mte)[0]:
                rows.append(dict(split=key, model=name, run=se['run'][k], kind=se['kind'][k], t_start=se['t_start'][k],
                                 T_s=T[k], E_batt_J=Eb[k], E_pred_J=round(float(pr[k]), 2)))
    return table, rows


def voltage_loso(fits):
    res, rows = {}, []
    for train, test in (('s1', 's2'), ('s2', 's1')):
        s = fits[test]['_series']
        R, k = fits[train]['_series']['R'], fits[train]['_series']['slope']
        t, V, I = s['t'], s['V'], s['I']
        dt = np.diff(t)
        P = V * I
        variants = {'M_full_R_and_OCVslope_train': (R, k), 'A_R_only_flat_OCV': (R, 0.0),
                    'A_OCVslope_only_R0': (0.0, k)}
        res[f'train_{train}_test_{test}'] = {}
        for name, (r, kk) in variants.items():
            ocv0 = V[0] + r * I[0]          # anchor: measured voltage at the (parked) start of the test session
            half = 0.5 * kk * 12.8
            p = BatteryParams(name='jackal_loso', capacity_ah=12.8, ocv_soc=(0.0, 1.0),
                              ocv_v=(ocv0 - half, ocv0 + half + 1e-9), r_int_ohm=r, v_cutoff=0.0, p_idle_w=0.0,
                              eta_drive=1.0, sources={f: 'loso' for f in ('capacity_ah', 'ocv_soc', 'ocv_v', 'r_int_ohm',
                                                                          'v_cutoff', 'p_idle_w', 'eta_drive',
                                                                          'regen_fraction', 'soc_min')})
            b = Battery(p, soc0=0.5)
            # measured terminal power over [t_k, t_k+1) predicts V and I at t_k (state before the step)
            o = b.run(P[:-1], dt)
            vp, ip = o['voltage_v'], o['current_a']
            e = vp - V[:-1]
            res[f'train_{train}_test_{test}'][name] = dict(
                RMSE_V=round(float(np.sqrt(np.mean(e ** 2))), 4), MAE_V=round(float(np.mean(np.abs(e))), 4),
                end_err_V=round(float(np.median(e[-60:])), 4),
                RMSE_I_A=round(float(np.sqrt(np.mean((ip - I[:-1]) ** 2))), 4))
            if name.startswith('M_full'):
                for kk_ in range(0, len(vp), 5):
                    rows.append(dict(split=f'train_{train}_test_{test}', t=round(float(t[kk_]), 3), V_meas=round(float(V[kk_]), 4),
                                     V_pred=round(float(vp[kk_]), 4), I_meas=round(float(I[kk_]), 4), I_pred=round(float(ip[kk_]), 4)))
        e0 = V - V[0]
        res[f'train_{train}_test_{test}']['B_const_V_start'] = dict(RMSE_V=round(float(np.sqrt(np.mean(e0[:-1] ** 2))), 4),
                                                                    MAE_V=round(float(np.mean(np.abs(e0[:-1]))), 4),
                                                                    end_err_V=round(float(-np.median(e0[-60:])), 4))
    return res, rows


def main():
    data = {k: load(k) for k in SESS}
    fits = {k: fit_session(k, data[k]) for k in SESS}
    for k in SESS:
        seg = data[k]['seg']
        eb, em = recompute_segments(data[k], seg)
        fits[k]['segment_recompute_check'] = dict(
            E_batt_max_abs_diff_J=round(float(np.max(np.abs(eb - seg['E_batt_J']))), 3),
            E_motor_max_abs_diff_J=round(float(np.max(np.abs(em - seg['E_motor_J']))), 3), n=int(len(eb)))
    fits['s2']['slope_efficiency'] = slope_efficiency(data['s2']['seg'], fits['s2']['idle']['P_idle_W'])
    energy, erows = energy_loso(fits, data)
    volt, vrows = voltage_loso(fits)
    pooled = dict(
        R_ohm_mean=round(float(np.mean([fits[k]['r_int']['dI_gt_0.5']['R_ohm'] for k in SESS])), 4),
        ocv_slope_V_per_Ah_mean=round(float(np.mean([fits[k]['ocv']['slope_V_per_Ah'] for k in SESS])), 4),
        P_idle_W_mean=round(float(np.mean([fits[k]['idle']['P_idle_W'] for k in SESS])), 2))
    for k in SESS:
        fits[k].pop('_series')
    res = dict(sessions=fits, pooled=pooled, energy_loso=energy, voltage_loso=volt,
               git_head=subprocess.run(['git', 'rev-parse', '--short', 'HEAD'], cwd=ROOT, capture_output=True,
                                       text=True).stdout.strip(),
               label_branch=BRANCH,
               label_branch_commit=subprocess.run(['git', 'rev-parse', '--short', BRANCH], cwd=ROOT,
                                                  capture_output=True, text=True).stdout.strip())
    (OUT / 'fit_results.json').write_text(json.dumps(res, indent=1))
    for fn, rows in (('validation_segments.csv', erows), ('validation_voltage.csv', vrows)):
        with open(OUT / fn, 'w', newline='') as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    print(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
