#!/usr/bin/env python3
"""Grass (session 2) vs asphalt (session 1) label comparison, separating the slope (out vs back) from the surface.

Input: the per-segment CSVs of build_trajectory_labels.py for both sessions (kind == 'pass' rows only; flagged
slow/turning/short units are excluded from the comparison but counted). Effects are reported as differences of
medians with 95 % bootstrap CIs, resampling (a) whole passes (honest but few clusters: 3 asphalt, 5 grass) and
(b) contiguous blocks of 3 segments within passes (more resamples, assumes blocks ~independent). Slope: grass "back"
vs "out" (and asphalt return vs outbound), with the mean pitch per direction. Surface: grass vs asphalt within the
SAME direction class where possible, and pooled. Never a terrain-discrimination claim beyond these two surfaces/sessions.
Usage: compare_sessions.py --a <asphalt_segment.csv> --b <grass_segment.csv> --out <dir>
"""

if __package__:
    from .output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
else:
    try:
        from output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
    except ModuleNotFoundError:  # importlib file-based loading from repository tests
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
import argparse
import csv
import json
from pathlib import Path

import numpy as np

LABELS = ['Mz', 'Mz_1_15', 'Momega', 'E_batt_drive_J', 'E_motor_J', 'E_batt_J', 'T_s', 'v_wheel', 'dV_wheel',
          'pitch_mean_deg', 'pitch_max_deg', 'roll_max_deg', 'gy_peak', 'gx_peak']
rng = np.random.default_rng(0)


def load(p):
    rows = [r for r in csv.DictReader(open(p)) if r['kind'] == 'pass']
    keep = [r for r in rows if not (int(r['flag_slow']) or int(r['flag_turning']) or int(r['flag_short']))]
    return rows, keep


def vals(rows, k):
    return np.array([float(r[k]) for r in rows if r.get(k) not in (None, '', 'None')])


def boot_diff(A, B, k, mode, n=5000):
    """median(B) − median(A); resample passes ('pass') or 3-segment blocks ('block') independently in A and B."""
    def groups(R):
        if mode == 'pass':
            g = {}
            for r in R: g.setdefault(r['run'], []).append(r)
            return list(g.values())
        out, g = [], {}
        for r in R: g.setdefault(r['run'], []).append(r)
        for v in g.values():
            v = sorted(v, key=lambda r: float(r['s0_m']))
            out += [v[i:i + 3] for i in range(0, len(v), 3)]
        return out
    gA, gB = groups(A), groups(B)
    if not gA or not gB:
        return None
    est = float(np.median(vals(B, k)) - np.median(vals(A, k)))
    d = []
    for _ in range(n):
        a = [r for i in rng.integers(0, len(gA), len(gA)) for r in gA[i]]
        b = [r for i in rng.integers(0, len(gB), len(gB)) for r in gB[i]]
        d.append(np.median(vals(b, k)) - np.median(vals(a, k)))
    lo, hi = np.percentile(d, [2.5, 97.5])
    return dict(diff=round(est, 4), ci=[round(float(lo), 4), round(float(hi), 4)],
                excludes_0=bool(lo > 0 or hi < 0), groups=[len(gA), len(gB)])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--a', required=True, help='asphalt (session 1) segment csv')
    ap.add_argument('--b', required=True, help='grass (session 2) segment csv')
    ap.add_argument('--out', required=True, type=Path)
    add_overwrite_argument(ap); a = ap.parse_args(); guard_outputs([a.out], overwrite=a.overwrite)
    (Aall, A), (Ball, B) = load(a.a), load(a.b)
    res = {'n_units': {'asphalt': [len(Aall), len(A)], 'grass': [len(Ball), len(B)]}, 'summary': {}, 'effects': {}}
    for name, R in (('asphalt', A), ('grass', B)):
        for d in sorted({r['direction'] for r in R}):
            S = [r for r in R if r['direction'] == d]
            res['summary'][f'{name}/{d}'] = {k: dict(n=len(vals(S, k)), median=round(float(np.median(vals(S, k))), 4)) for k in LABELS if len(vals(S, k))}
    dirs = lambda R, keys: [r for r in R if r['direction'] in keys]
    comps = {
        'slope: grass back − grass out': (dirs(B, {'out'}), dirs(B, {'back'})),
        'slope: asphalt return − asphalt outbound': (dirs(A, {'outbound', 'out'}), dirs(A, {'return', 'back'})),
        'surface: grass out − asphalt (all)': (A, dirs(B, {'out'})),
        'surface: grass back − asphalt (all)': (A, dirs(B, {'back'})),
        'surface: grass (all) − asphalt (all)': (A, B),
    }
    for cname, (X, Y) in comps.items():
        res['effects'][cname] = {k: {m: boot_diff(X, Y, k, m) for m in ('pass', 'block')} for k in LABELS if len(vals(X, k)) and len(vals(Y, k))}
    a.out.mkdir(parents=True, exist_ok=True)
    json.dump(res, open(a.out / 'grass_vs_asphalt.json', 'w'), indent=1)
    L = ['| Comparison | Label | Δ median | 95 % CI (resample passes) | 95 % CI (resample 3-segment blocks) |', '|---|---|---|---|---|']
    for c, D in res['effects'].items():
        for k in ('Mz', 'Momega', 'E_batt_drive_J', 'E_motor_J', 'v_wheel', 'pitch_mean_deg'):
            if k in D and D[k]['pass'] and D[k]['block']:
                p, b = D[k]['pass'], D[k]['block']
                L.append(f"| {c} | {k} | {p['diff']} | [{p['ci'][0]}, {p['ci'][1]}]{' *' if p['excludes_0'] else ''} ({p['groups'][0]} vs {p['groups'][1]} passes) | "
                         f"[{b['ci'][0]}, {b['ci'][1]}]{' *' if b['excludes_0'] else ''} |")
    (a.out / 'grass_vs_asphalt.md').write_text('\n'.join(L) + '\n\n* = interval excludes 0.\n')
    print('\n'.join(L))


if __name__ == '__main__':
    main()
