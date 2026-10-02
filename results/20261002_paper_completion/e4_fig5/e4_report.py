#!/usr/bin/env python3
"""E4 (paper Fig. 5) scoring on field E, against the criteria fixed before any E4 drive (WORKLOG ~15:45 UTC):
  Mz path: measured Mz x m < 50 % of the baseline drive in EVERY round; Momega path: Momega x m < 50 % of baseline in
  every round; all gates PASS. Mp_sim path: prediction = it will NOT save commanded energy vs baseline (reported either
  way). Every metric is measured on every drive. Rounds = the alternation order of run_drive_test.sh (B, Mz, Mo, Mp) x 3.
Input : drive_test_analysis/drive_test_summary.json (scripts/analyze_drive_test.py). Output: drive_test_analysis/E4_REPORT.md
"""
import json
from pathlib import Path

D = Path(__file__).resolve().parent / 'drive_test_analysis'
s = json.loads((D / 'drive_test_summary.json').read_text())
TAG = {'e4_base': 'baseline', 'e4_Mz': 'Mz', 'e4_Momega': 'Momega', 'e4_Mpsim': 'Mp_sim'}
drives = []
for d in s['drives']:
    name = Path(d['capture']).name
    kind = next((v for k, v in TAG.items() if f'_{k}_' in f'_{name}_' or k in name), None)
    drives.append({**d, 'kind': kind, 'name': name})
drives.sort(key=lambda d: d['name'])          # capture folders are time-stamped -> drive order
MEAS = {'Mz': 'measured_Mz_x_m', 'Momega': 'measured_Momega_x_m', 'Mp_sim': 'measured_Mp_sim_total'}

rounds, cur = [], {}
for d in drives:
    if d['kind'] == 'baseline' and cur:
        rounds.append(cur); cur = {}
    cur[d['kind']] = d
if cur:
    rounds.append(cur)

L = ['# E4 (paper Fig. 5) — field E drive test', '',
     f"Window {s['window_m']} m; first and last window excluded. Measured on every drive: Mz × m, Momega × m, "
     'Mp_sim total (commanded-energy proxy, NOT measured power).', '',
     '| Drive | Path | Length (m) | Mz × m | Momega × m | Mp_sim total | Gates | Stuck |', '|---|---|---|---|---|---|---|---|']
for d in drives:
    L.append(f"| `{d['name']}` | {d['kind']} | {d['track_length_m']} | {d['measured_Mz_x_m']} | {d['measured_Momega_x_m']} | "
             f"{d['measured_Mp_sim_total']} | {'PASS' if not d['gate_failures'] else d['gate_failures']} | {d['stuck']} |")
L += ['', '## Paired with the baseline drive of the same round (ratio = path / baseline, on the path\'s own metric '
      'and on the other two)', '', '| Round | Path | Mz ratio | Momega ratio | Mp_sim ratio | Length ratio |', '|---|---|---|---|---|---|']
verdict = {'Mz': [], 'Momega': [], 'Mp_sim': []}
for i, r in enumerate(rounds, 1):
    b = r.get('baseline')
    for k in ('Mz', 'Momega', 'Mp_sim'):
        p = r.get(k)
        if not (b and p):
            L.append(f'| {i} | {k} | missing drive | | | |'); verdict[k].append(None); continue
        rat = {m: (p[f] / b[f] if p[f] is not None and b[f] else None) for m, f in MEAS.items()}
        verdict[k].append(rat[k])
        fmt = lambda v: '—' if v is None else f'{v:.2f}'
        L.append(f"| {i} | {k} | {fmt(rat['Mz'])} | {fmt(rat['Momega'])} | {fmt(rat['Mp_sim'])} | "
                 f"{p['track_length_m'] / b['track_length_m']:.2f} |")
gates_ok = all(not d['gate_failures'] for d in drives)
L += ['', '## Pre-registered criteria', '',
      f"- Gates PASS on every drive: **{gates_ok}**"]
for k in ('Mz', 'Momega'):
    v = verdict[k]
    ok = bool(v) and all(x is not None and x < 0.5 for x in v)
    L.append(f"- {k} path, own metric < 50 % of baseline in every round ({', '.join('—' if x is None else f'{x:.2f}' for x in v)}): "
             f"**{'PASS' if ok and gates_ok else 'FAIL'}**")
v = verdict['Mp_sim']
L.append(f"- Mp_sim path vs baseline commanded energy ({', '.join('—' if x is None else f'{x:.2f}' for x in v)}); prediction "
         f"was 'no saving' (ratio ≥ 1): **{'prediction held' if v and all(x is not None and x >= 1 for x in v) else 'prediction did not hold in every round'}**")
(D / 'E4_REPORT.md').write_text('\n'.join(L) + '\n')
print('\n'.join(L))
