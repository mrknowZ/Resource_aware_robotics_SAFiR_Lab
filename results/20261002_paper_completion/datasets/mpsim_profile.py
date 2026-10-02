"""Profile Mp_sim of a dataset against terrain and controller state (read-only). W2, 2026-10-02.
usage: python3 mpsim_profile.py DATASET_NAME [OUT_JSON]
Per sample: grade over the label window from the robot's own z (NED z, + = descending -> negative grade), the
mean commanded throttle over the 5 s BEFORE the window (controller state carried in), and surface. Reports Spearman
correlations of Mp_sim with grade, prior throttle, Mz and speed, and per-surface means."""
import json, sys
import numpy as np
REPO = '/home/holetown/resource_aware_exploration/datasets/'
name = sys.argv[1]
d = json.load(open(REPO + name + '/dataset/dataset.json'))
lab = json.load(open(REPO + name + '/surface_labels.json'))['labels']
caps = {}
for s in d['samples']:
    if s['run_id'] in caps: continue
    for src in [name, name.replace('_pair_drone', '_drone_p15w2').replace('_pair_front', '_drone_p15w2')]:
        try:
            caps.update({i['run_id']: i['capture'] for i in json.load(open(REPO + src + '/imports.json'))}); break
        except FileNotFoundError:
            continue
def rank(x): return np.argsort(np.argsort(x))
def sp(a, b): return float(np.corrcoef(rank(np.asarray(a)), rank(np.asarray(b)))[0, 1])
rows = []
for s in d['samples']:
    if 'Mp_sim' not in s: continue
    cap = caps[s['run_id']]
    p = np.loadtxt(cap + '/Husky1/pose_world_frame.txt'); c = np.loadtxt(cap + '/Husky1/control.txt', comments='#')
    a = s['alpha_s']; z0, z1 = np.interp([s['t'] - a, s['t'] + a], p[:, 0], p[:, 3])
    grade = float(-(z1 - z0) / (2 * a * s['speed_m_s']))
    m = (c[:, 0] >= s['t'] - a - 5) & (c[:, 0] < s['t'] - a)
    prior = float(np.clip(c[m, 9], 0, None).mean()) if m.any() else float('nan')
    rows.append(dict(Mp_sim=s['Mp_sim'], grade=grade, prior=prior, Mz=s['Mz'], speed=s['speed_m_s'],
                     surface=lab[s['patch_id']]['surface'], run=s['run_id']))
ok = [r for r in rows if np.isfinite(r['prior'])]
out = {'dataset': name, 'n': len(rows),
       'spearman_Mp_sim_vs': {k: sp([r['Mp_sim'] for r in ok], [r[k] for r in ok]) for k in ('grade', 'prior', 'Mz', 'speed')},
       'per_surface_mean': {k: float(np.mean([r['Mp_sim'] for r in rows if r['surface'] == k]))
                            for k in sorted({r['surface'] for r in rows})},
       'grade_range': [float(min(r['grade'] for r in rows)), float(max(r['grade'] for r in rows))]}
print(json.dumps(out))
if len(sys.argv) > 2: json.dump(dict(out, rows=rows), open(sys.argv[2], 'w'), indent=1)
