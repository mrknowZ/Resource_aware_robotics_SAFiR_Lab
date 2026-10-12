#!/usr/bin/env python3
"""C4 energy telemetry audit for the REAL Jackal j100_0751 (closing plan, 2026-10-11). Light compute (numpy).

Are P = V·I and E = ∫P dt physically interpretable? The checks use quantities that are partly independent:
  1. MCU current decomposition: I_total (measured_currents.0) vs I_computer + I_drive + I_user (.1 + .2 + .3).
  2. MCU total current vs BMS current (bms/state.current).
  3. Coulomb counting: ∫ I_total dt (Ah) vs the drop in BMS charge (Ah), over each recording.
  4. Pack internal resistance: least squares V = OCV − R·I over short windows (60 s, OCV drift removed per window);
     the median R must be physically plausible (0.02–0.30 Ω for a 24 V Li-ion pack) and consistent across sessions.
  5. Motor electrical power: V·(I_left + I_right) from motor feedback (50 Hz) vs V·I_drive (MCU, 1 Hz), while driving.
  6. Plausibility: idle W; driving W; J/m and idle-corrected (incremental) J/m at the driving speed; sign checks.
Verdict per check and overall: VALID / PARTIAL / BLOCKED (rules in the code, fixed before running).
Usage: energy_audit.py OUT_DIR   (reads the clean_v1 tables of sessions 1–3)
"""

if __package__:
    from .output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
else:
    try:
        from output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
    except ModuleNotFoundError:  # importlib file-based loading from repository tests
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_outdoor_patch_labels import read_table  # noqa: E402

REC = {'s1': 'datasets/field/20260926_jackal_outdoor_s1/clean_v1/tables',
       's2': 'datasets/field/20261004_jackal_outdoor_s2/20261004T215917Z_j100_0751_s2_grass_gravel_clean_v1/tables',
       's3r1': 'datasets/field/20261007_jackal_outdoor_s3/20261007T212358Z_j100_0751_s3_clean_v1/tables',
       's3r2': 'datasets/field/20261007_jackal_outdoor_s3/20261007T220054Z_j100_0751_s3_clean_v1/tables'}


def trap(t, y):
    return float(np.trapz(y, t))


def audit(tdir):
    pw = read_table(ROOT / tdir / 'platform__mcu__status__power.csv.gz'); bms = read_table(ROOT / tdir / 'platform__bms__state.csv.gz')
    fb = read_table(ROOT / tdir / 'platform__motors__feedback.csv.gz'); od = read_table(ROOT / tdir / 'platform__odom.csv.gz')
    t = pw['t']; V = pw['measured_voltages.0']; I0 = pw['measured_currents.0']
    Ip = pw['measured_currents.1'] + pw['measured_currents.2'] + pw['measured_currents.3']; Idr = pw['measured_currents.2']
    r = {}
    # 1 decomposition
    rel = np.abs(I0 - Ip) / np.maximum(I0, 0.1); r['c1_decomposition_rel_err_median'] = float(np.median(rel)); r['c1_p95'] = float(np.percentile(rel, 95))
    # 2 MCU vs BMS current
    Ib = np.interp(t, bms['t'], bms['current']); r['c2_mcu_vs_bms_current_median_abs_A'] = float(np.median(np.abs(I0 - Ib)))
    r['c2_identical_fraction'] = float(np.mean(np.abs(I0 - Ib) < 1e-3))
    # 3 coulomb counting
    ah = trap(t, I0) / 3600; dq = float(bms['charge'][0] - bms['charge'][-1])
    r.update(c3_integrated_Ah=ah, c3_bms_charge_drop_Ah=dq, c3_rel_diff=float(abs(ah - dq) / max(dq, 1e-6)),
             c3_bms_percentage_drop=float(bms['percentage'][0] - bms['percentage'][-1]), duration_s=float(t[-1] - t[0]))
    # 4 internal resistance
    Rs = []
    for t0 in np.arange(t[0], t[-1] - 60, 30):
        m = (t >= t0) & (t < t0 + 60)
        if m.sum() > 40 and np.ptp(I0[m]) > 1.0:
            A = np.c_[np.ones(m.sum()), -I0[m], t[m] - t0]; c, *_ = np.linalg.lstsq(A, V[m], rcond=None); Rs.append(c[1])
    r['c4_R_int_median_ohm'] = float(np.median(Rs)) if Rs else None; r['c4_R_int_iqr'] = [float(np.percentile(Rs, 25)), float(np.percentile(Rs, 75))] if Rs else None
    r['c4_windows'] = len(Rs)
    # 5 motor power vs MCU drive power while moving
    v = np.abs(np.interp(t, od['t'], od['vx'])); mov = v > 0.3
    Pm = np.interp(fb['t'], t, V) * (np.abs(fb['drivers.0.current']) + np.abs(fb['drivers.1.current']))
    Pm1 = np.array([Pm[(fb['t'] >= a) & (fb['t'] < a + 1)].mean() if ((fb['t'] >= a) & (fb['t'] < a + 1)).any() else np.nan for a in t])
    Pd = V * Idr; ok = mov & np.isfinite(Pm1)
    r['c5_motor_W_mean_moving'] = float(np.nanmean(Pm1[ok])) if ok.any() else None
    r['c5_mcu_drive_W_mean_moving'] = float(np.mean(Pd[ok])) if ok.any() else None
    r['c5_corr_1Hz'] = float(np.corrcoef(Pm1[ok], Pd[ok])[0, 1]) if ok.sum() > 10 else None
    # 6 plausibility
    P = V * I0; still = v < 0.005
    r['c6_idle_W_median'] = float(np.median(P[still])) if still.any() else None
    r['c6_moving_W_median'] = float(np.median(P[mov])) if mov.any() else None
    speed = float(np.median(v[mov])) if mov.any() else None; r['c6_speed_moving_median'] = speed
    if speed:
        r['c6_J_per_m_total'] = r['c6_moving_W_median'] / speed
        r['c6_J_per_m_incremental'] = (r['c6_moving_W_median'] - r['c6_idle_W_median']) / speed
    r['c6_negative_power_fraction'] = float(np.mean(P < 0))
    return r


def main():
    overwrite = consume_overwrite_flag()
    guard_outputs([sys.argv[1]], overwrite=overwrite)
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); res = {k: audit(v) for k, v in REC.items()}
    # verdict rules (fixed before running)
    c1 = all(x['c1_decomposition_rel_err_median'] < 0.05 for x in res.values())
    c3 = all(x['c3_rel_diff'] < 0.10 for x in res.values() if x['c3_bms_charge_drop_Ah'] > 0.05)
    Rm = [x['c4_R_int_median_ohm'] for x in res.values() if x['c4_R_int_median_ohm'] is not None]
    c4 = bool(Rm) and all(0.02 <= R <= 0.30 for R in Rm) and (max(Rm) / min(Rm) < 2.0)
    c5 = all((x['c5_corr_1Hz'] or 0) > 0.7 for x in res.values() if x['c5_corr_1Hz'] is not None)
    c6 = all(x['c6_negative_power_fraction'] < 0.01 and (x['c6_moving_W_median'] or 0) > (x['c6_idle_W_median'] or 1e9) for x in res.values())
    checks = dict(C1_current_decomposition=c1, C3_coulomb_vs_bms=c3, C4_internal_resistance=c4, C5_motor_vs_mcu_drive=c5, C6_plausibility=c6)
    same_source = all(x['c2_identical_fraction'] > 0.95 for x in res.values())
    verdict = 'VALID' if all(checks.values()) else ('PARTIAL' if sum(checks.values()) >= 3 else 'BLOCKED')
    summ = dict(verdict=verdict, checks=checks,
                note_c2=('MCU and BMS current are identical (same sensor), so C3 is a consistency check of the BMS '
                         'integrator, not an independent current measurement') if same_source else 'MCU and BMS currents differ',
                recordings=res)
    json.dump(summ, open(out / 'energy_audit.json', 'w'), indent=1); print(json.dumps(summ, indent=1))


if __name__ == '__main__':
    main()
