#!/usr/bin/env python3
"""Choose ONE route on a drone image by trading off vibration Mz, bumpiness Momega and motor energy (REAL data, offline).

Input: maps_<tag>.npz written by plan_from_drone_image.py (DINOv2 predictions of Mz, Momega and motor energy per 1.5 m on
one drone image; unknown cells blocked). Light: numpy only, no GPU.
1. Candidates (ml/costmap/multiobjective.plan): Dijkstra on each weight setting of the NORMALISED layers (each layer
   divided by its median over known cells, so the weights are comparable): shortest, least Mz, least Momega, least
   energy, two mixes, plus 2 spatially different alternatives.
2. Score every candidate in REAL units (score_path): integral of Mz and Momega along the path (value x metres), motor
   energy (J; per-1.5 m prediction / 1.5 = J/m), length.
3. Pareto set: a path beaten on every metric by another path is dropped.
4. Choice per mission profile (multiobjective.choose): each metric divided by the shortest path's value, weighted sum;
   a detour must lower that sum by at least --min-gain (default 5 %) or the shortest path is kept (smaller predicted
   gains are inside the model's error: within-surface differences were not reliable in the earlier tests).
Safety: no clearance or tilt layer exists from one drone image -> OFFLINE research fallback; obstacles (cars, posts)
are avoided only when the model marks them unknown. Motor energy is V x (I_L + I_R), NOT the paper's battery Mp.
Missions (--mission rescue / explore): print a mission brief (goal, weights, drive speed for the human, tip limit, safety
status) BEFORE the plan and report that mission's choice first.
Usage: multiobjective_drone_routes.py --maps DIR/maps_clip.npz [--actual-path JSON] --out DIR [--mission rescue|explore]
"""
import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT))
from ml.costmap import multiobjective as mo  # noqa: E402

V_REF = 0.54   # m/s, joystick reference speed in session 3 (docs/field/JACKAL_REFERENCE.md)
FALLBACK = 'OFFLINE research only: no clearance or tilt layer from a single drone image; obstacles only via unknown cells'
SEARCH = (  # (tag, label, weights on the normalised layers); w_T = small distance term in every setting
    ('shortest', 'shortest', mo.Weights(w_T=1.0, w_M=0.0)),
    ('min_Mz', 'least vibration Mz', mo.Weights(w_T=0.05, w_M=1.0)),
    ('min_Momega', 'least bumpiness Mω', mo.Weights(w_T=0.05, w_M=0.0, w_W=1.0)),
    ('min_energy', 'least motor energy', mo.Weights(w_T=0.05, w_M=0.0, w_E=1.0)),
    ('mix_equal', 'mix: Mz + Mω + energy', mo.Weights(w_T=0.05, w_M=1 / 3, w_W=1 / 3, w_E=1 / 3)),
    ('mix_ride', 'mix: Mz + Mω', mo.Weights(w_T=0.05, w_M=0.5, w_W=0.5)),
)
COLOURS = {'shortest': '#222222', 'min_Mz': '#7b2fbe', 'min_Momega': '#d6457a', 'min_energy': '#f08a24',
           'mix_equal': '#2f6fb2', 'mix_ride': '#1a9e8f', 'diverse0': '#8c8c8c', 'diverse1': '#b5b5b5'}
PROFILES = {  # mission -> weights on (Mz, Momega, energy, length), each relative to the shortest path
    'balanced': dict(mz_integral=1.0, momega_integral=1.0, energy=1.0),
    'gentle ride (sensors, data quality)': dict(mz_integral=1.0, momega_integral=1.0, energy=0.25),
    'low battery': dict(mz_integral=0.25, momega_integral=0.25, energy=1.0),
    'in a hurry': dict(mz_integral=0.25, momega_integral=0.25, energy=0.25, length_m=1.0),
    'rescue (carry a person: slow, least shaking)': dict(mz_integral=1.0, momega_integral=1.0, energy=0.1),
    'explore (cover ground: short, fast)': dict(mz_integral=0.1, momega_integral=0.1, energy=0.5, length_m=1.0),
}
# Mission -> speed the HUMAN driver is told to use (joystick), and what the mission optimises. Only 0.54 m/s was ever
# driven: every prediction (Mz, Mw, energy) is for about 0.54 m/s; other speeds are NOT validated (one-speed data).
MISSIONS = {
    'rescue': dict(profile='rescue (carry a person: slow, least shaking)', v_drive=0.4,
                   goal='least vibration and bumpiness; energy and length matter little'),
    'explore': dict(profile='explore (cover ground: short, fast)', v_drive=1.0,
                    goal='shortest path first, then energy; shaking matters little'),
}
KEYS = ('mz_integral', 'momega_integral', 'energy', 'length_m')


def layers(z, normalise):
    known = z['known'] & np.isfinite(z['pred_Mz']) & np.isfinite(z['pred_Momega']) & np.isfinite(z['pred_E_motor_J'])
    mz, mw, e = (np.clip(z[k], 0, None).astype(float) for k in ('pred_Mz', 'pred_Momega', 'pred_E_motor_J'))
    e = e / 1.5                                                                       # J per 1.5 m -> J/m
    if normalise:
        mz, mw, e = (m / np.median(m[known]) for m in (mz, mw, e))
    nan = lambda m: np.where(known, m, np.nan)
    return mo.CostLayers(cell_m=float(z['cell_m']), vibration=nan(mz), bumpiness=nan(mw), energy_per_m=nan(e), blocked=~known,
                         v_ref=1.0 if normalise else V_REF,
                         labels={'domain': 'real (session 3 drone clip)', 'vibration': 'DINOv2 predicted Mz',
                                 'bumpiness': 'DINOv2 predicted Momega', 'energy_per_m': 'DINOv2 predicted motor energy / 1.5 m (NOT battery Mp)',
                                 'normalised': bool(normalise)})


def mission_brief(mission, safety):
    """What the planner is about to optimise, said BEFORE the plan, so the operator can stop it."""
    m = MISSIONS[mission]; w = PROFILES[m['profile']]
    return [f'## Mission brief: {mission}',
            f"- Goal: {m['goal']}.",
            f"- Weights on (Mz, Mω, energy, length): {', '.join(f'{w.get(k, 0):g}' for k in KEYS)}.",
            f"- Drive speed for the human driver: {m['v_drive']} m/s (joystick). Predictions are for about {V_REF} m/s "
            f"only; effects of other speeds are NOT validated.",
            f'- Tip-over limit: {safety.theta_tip_deg:g}° (user setting, not measured); '
            f'NOT checked here: no tilt layer from one drone image.',
            f'- Safety status: {FALLBACK}.',
            '- A human drives; nothing here sends commands to the robot.']


def actual_scores(path_px, z, Lr):
    """The route the robot really drove, scored on the same predicted maps (unknown cells skipped, share reported)."""
    p = np.asarray(path_px, float); k = float(z['px_per_cell']); rc = np.c_[p[:, 1] / k - 0.5, p[:, 0] / k - 0.5]
    rc = np.clip(np.round(rc).astype(int), 0, np.array(Lr.vibration.shape) - 1)
    step = np.r_[np.hypot(*np.diff(p, axis=0).T) * Lr.cell_m / k, 0.]                     # metres along the drawn pixel path
    ok = np.isfinite(Lr.vibration[tuple(rc.T)]); g = lambda m: float(np.sum((step * m[tuple(rc.T)])[ok]))
    return dict(tag='robot_drove', length_m=float(step.sum()), mz_integral=g(Lr.vibration), momega_integral=g(Lr.bumpiness),
                energy=g(Lr.energy_per_m), known_share=float(ok.mean()))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--maps', required=True); ap.add_argument('--actual-path'); ap.add_argument('--out', required=True)
    ap.add_argument('--name', default=None); ap.add_argument('--min-gain', type=float, default=0.05)
    ap.add_argument('--mission', choices=sorted(MISSIONS), default=None,
                    help='print the mission brief and report this mission\'s choice first (all profiles are still scored)')
    a = ap.parse_args(); out = Path(a.out); out.mkdir(parents=True, exist_ok=True); z = np.load(a.maps)
    name = a.name or Path(a.maps).parent.name
    Ln, Lr = layers(z, True), layers(z, False); safety = mo.Safety(research_fallback=FALLBACK)
    brief = mission_brief(a.mission, safety) if a.mission else []
    if brief:
        print('\n'.join(brief) + '\n')
    st, gl = tuple(map(int, z['start'])), tuple(map(int, z['goal']))
    cands = mo.candidate_paths(Ln, safety, st, gl, [w for _, _, w in SEARCH], n_diverse=2, diverse_radius_m=2.0,
                               base_weights=SEARCH[4][2])
    tagmap = {f'w{i}': t for i, (t, _, _) in enumerate(SEARCH)}
    named = [(tagmap.get(t, t), p) for t, p in cands]
    # duplicates were removed by candidate_paths; a setting whose path equals an earlier one keeps the earlier tag
    same_as = {t: next(t2 for t2, p2 in named if p2 == mo.plan(Ln, w, safety, st, gl)[0]) for t, _, w in SEARCH}
    scored = [dict(tag=t, path=p, **mo.score_path(p, Lr, mo.Weights(w_M=1.0, w_W=1.0, w_E=1.0), safety)) for t, p in named]
    v_time = MISSIONS[a.mission]['v_drive'] if a.mission else V_REF
    for s in scored:
        s['time_s'] = s['length_m'] / v_time
    choices = {}
    for prof, w in PROFILES.items():
        best, J, par = mo.choose(scored, w, 'shortest', KEYS, a.min_gain)
        choices[prof] = dict(chosen=best, J={k: round(v, 4) for k, v in J.items()})
    ref = next(s for s in scored if s['tag'] == 'shortest')
    act = actual_scores(json.load(open(a.actual_path)), z, Lr) if a.actual_path else None
    # ---------- tables
    lab = {t: l for t, l, _ in SEARCH}; lab.update(diverse0='alternative 1 (spatially different)', diverse1='alternative 2 (spatially different)',
                                                   robot_drove='robot actually drove (reference, not a candidate)')
    rat = lambda s, k: s[k] / ref[k]
    L = [f'## {name}', '', '| path | length m | ΣMz (Mz·m) | ΣMω (Mω·m) | motor energy J | Mz / Mω / energy / length vs shortest | Pareto |',
         '|---|---|---|---|---|---|---|']
    for s in scored + ([act] if act else []):
        par = '—' if s['tag'] == 'robot_drove' else ('yes' if mo.choose(scored, {}, 'shortest', KEYS)[2][s['tag']] else 'no (beaten on all)')
        L.append(f"| {lab[s['tag']]} | {s['length_m']:.1f} | {s['mz_integral']:.2f} | {s['momega_integral']:.3f} | {s['energy']:.0f} | "
                 f"{rat(s, 'mz_integral'):.2f} / {rat(s, 'momega_integral'):.2f} / {rat(s, 'energy'):.2f} / {rat(s, 'length_m'):.2f} | {par} |")
    dup = {t: s for t, s in same_as.items() if s != t}
    if dup:
        L += ['', 'Same path as another setting: ' + ', '.join(f'{lab[t]} = {lab[s]}' for t, s in dup.items())]
    if act:
        L += ['', f"Robot route: {act['known_share']:.0%} of its cells known to the model (unknown cells not counted)."]
    L += ['', f'Choice rule: Pareto set only; a detour must beat the shortest path by at least {a.min_gain:.0%} on the weighted score.',
          '', '| mission profile (weights on Mz, Mω, energy, length) | chosen path | its score (shortest = sum of weights) |', '|---|---|---|']
    for prof, c in choices.items():
        w = PROFILES[prof]; ws = ', '.join(f"{w.get(k, 0):g}" for k in KEYS)
        L.append(f"| {prof} ({ws}) | {lab[c['chosen']]} | {c['J'][c['chosen']]:.3f} (shortest {c['J']['shortest']:.3f}) |")
    if a.mission:
        m = MISSIONS[a.mission]; c = choices[m['profile']]
        L = brief + ['', f"**Mission {a.mission}: chosen path = {lab[c['chosen']]}**, "
                         f"{next(s for s in scored if s['tag'] == c['chosen'])['length_m']:.1f} m, about "
                         f"{next(s for s in scored if s['tag'] == c['chosen'])['time_s']:.0f} s at {m['v_drive']} m/s.", ''] + L
    (out / f'{name}.md').write_text('\n'.join(L) + '\n')
    json.dump(dict(name=name, maps=a.maps, mission=a.mission, safety=FALLBACK, layers=Lr.labels, v_ref=V_REF, profiles=PROFILES, choices=choices,
                   candidates=[{k: v for k, v in s.items() if k not in ('path', 'feasibility')} | {'cells': [list(map(int, c)) for c in s['path']]}
                               for s in scored], robot_drove=act, same_as=same_as),
              open(out / f'{name}.json', 'w'), indent=1)
    # ---------- figure: candidate routes on the drone image, chosen ones marked
    import cv2
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    img = cv2.imread(str(ROOT / str(z['image'])))[..., ::-1]; k = float(z['px_per_cell'])
    xy = lambda path: np.array([((c + 0.5) * k, (r + 0.5) * k) for r, c in path])
    chosen_by = {}
    for prof, c in choices.items():
        chosen_by.setdefault(c['chosen'], []).append(prof.split(' (')[0])
    fig, ax = plt.subplots(figsize=(11, 11), constrained_layout=True)
    ax.imshow(img); unk = np.where(np.isfinite(Lr.vibration), np.nan, 1.0)
    ax.imshow(unk, extent=[0, unk.shape[1] * k, unk.shape[0] * k, 0], cmap='Greys', vmin=0, vmax=1.5, alpha=0.45)
    for s in scored:
        q = xy(s['path']); ch = s['tag'] in chosen_by
        txt = f"{lab[s['tag']]} ({s['length_m']:.1f} m)" + (f"  ← chosen: {', '.join(chosen_by[s['tag']])}" if ch else '')
        ax.plot(q[:, 0], q[:, 1], color=COLOURS.get(s['tag'], '#555555'), lw=5 if ch else 2, ls='--' if s['tag'] == 'shortest' else '-', label=txt)
    if a.actual_path:
        p = np.asarray(json.load(open(a.actual_path))); ax.plot(p[:, 0], p[:, 1], color='#1f77b4', lw=2, ls=':', label='robot actually drove')
    for c_ in (st, gl):
        ax.plot((c_[1] + 0.5) * k, (c_[0] + 0.5) * k, 'wo', ms=14, mec='k', mew=2)
    vy, vx = np.nonzero(np.isfinite(Lr.vibration)); ax.set_xlim(vx.min() * k - 40, vx.max() * k + 40); ax.set_ylim(vy.max() * k + 40, vy.min() * k - 40)
    ax.axis('off'); ax.legend(loc='lower left', fontsize=10, framealpha=0.9)
    ax.set_title(f'{name}: candidate routes (grey = unknown, blocked); thick = chosen by a mission profile', fontsize=12)
    fig.savefig(out / f'{name}.png', dpi=70); plt.close(fig)
    print('\n'.join(L))


if __name__ == '__main__':
    main()
