#!/usr/bin/env python3
"""Level vs tilt-aware drone projection, tested with the Husky bumper as an INDEPENDENT fiducial (offline).

2026-10-02, paper-completion W5. Question: does the level-flight nadir homography
(``hercules_import.nadir_world_to_pixel``) misregister drone patches because the simulated camera '3' is
fixed to the airframe (no gimbal) while the glide-controlled drone pitches by up to ~10 deg?

For every drone frame of every run of an existing (level) dataset this recomputes, from the LOGGED poses only
(capture ``Drone1/pose_world_frame.txt`` + ``Husky1/pose_world_frame.txt``, the capture settings, the same spawn
and ground-plane rebase as ``import_scripted_capture.py``), four projections:

  level_plane  -- the existing homography (checked equal to the dataset manifest's ``world_to_pixel``)
  level_track  -- level, ground = Husky track height nearest the boresight ground point
  tilt_plane   -- full attitude (slerp at the image time) composed with the camera mount, ground z = 0
  tilt_track   -- full attitude + local track ground (the W5 ``*_tiltreg`` datasets)

The bumper (``pc_registration_check.detect_bumper``) is then mapped to the ground with each and compared with
the Husky pose at the image time (``frame_err_m``, the quantity of ``pc_registration_check.py``). The bumper is
never used to build a projection. If the camera were gimbal-stabilised, tilt-aware errors would be LARGER
than level ones on strongly tilted frames.

Also: a time-offset scan (drone pose/attitude evaluated at image time + delta; the pose row is logged ~0.24 s
AFTER each image) -- reported as a diagnostic only, never used to choose the projection.

Writes ``<out>/tiltcheck_<dataset>.json``. Interpreter: .venv-terrain/bin/python (numpy, scipy, PIL).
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
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / 'scripts'))
from ml.aerial_features import hercules_import as hi  # noqa: E402
from pc_registration_check import detect_bumper  # noqa: E402

VARIANTS = ('level_plane', 'level_track', 'tilt_plane', 'tilt_track')
DELTAS = [round(x, 2) for x in np.arange(-0.60, 0.41, 0.05)]


def staged_tables(cap, settings):
    """Rebase as import_scripted_capture.stage: + spawn offset, - global ground plane (z)."""
    s = json.loads(Path(settings).read_text())['Vehicles']
    meta = json.loads((cap / 'metadata.json').read_text())
    spawn = {n: np.array([float(s[n].get(k, 0.0)) for k in ('X', 'Y', 'Z')]) for n in ('Husky1', 'Drone1')}
    g = float(meta['ground_ned_z']) + spawn['Husky1'][2]
    out = {}
    for n in ('Husky1', 'Drone1'):
        P = np.loadtxt(cap / n / 'pose_world_frame.txt')
        P[:, 1] += spawn[n][0]; P[:, 2] += spawn[n][1]; P[:, 3] += spawn[n][2] - g
        out[n] = P
    return out['Husky1'], out['Drone1']


def projection(variant, drone, husky, t, intr, gap, t_att=None):
    p, q = hi.interpolate_ned_pose(drone, t, gap)
    if t_att is not None:                       # diagnostic: attitude from another time
        q = hi.interpolate_ned_pose(drone, t_att, gap)[1]
    if variant.startswith('level'):
        yaw = hi.quat_wxyz_to_yaw_ned(*q)
        q = np.array([math.cos(yaw / 2), 0.0, 0.0, math.sin(yaw / 2)])
    gz = 0.0
    if variant.endswith('track'):
        R = hi.quat_wxyz_to_matrix(q)
        b = (R @ hi.camera_mount_matrix(*intr['mount_rpy_deg']))[:, 0]
        c = p + R @ np.asarray(intr['mount_frd_m'])
        for _ in range(3):
            g = c + (gz - c[2]) / b[2] * b
            gz, _d = hi.local_ground_z_ned(husky, (g[1], g[0]))
    H, _c = hi.tilted_world_to_pixel(p, q, intr, ground_z_ned=gz)
    return H, gz


def to_ground(H, u, v):
    g = np.linalg.solve(H, np.array([u, v, 1.0]))
    return g[0] / g[2], g[1] / g[2]


def pix(H, e, n):
    q = H @ np.array([e, n, 1.0])
    return q[0] / q[2], q[1] / q[2]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('name', help='datasets/<name> (a level-projection drone dataset: its runs, frames, samples)')
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--gap', type=float, default=1.3, help='drone pose bracket limit (s), as the builds')
    add_overwrite_argument(ap)
    a = ap.parse_args()
    guard_outputs([a.out], overwrite=a.overwrite)
    ds = REPO / 'datasets' / a.name
    data = json.loads((ds / 'dataset' / 'dataset.json').read_text())
    runs = sorted({s['run_id'] for s in data['samples']})
    frames, max_level_dev = [], 0.0
    for run in runs:
        imp = ds / 'imports' / run
        man = json.loads((imp / 'run_manifest.json').read_text())
        prov = json.loads((imp / 'adapter_provenance.json').read_text())
        cap = Path(prov['capture']); settings = Path(prov['settings_source'])
        intr = hi.load_nadir_camera_intrinsics(settings, 'Drone1', '3')
        husky, drone = staged_tables(cap, settings)
        P = np.array([[float(r['t']), float(r['x']), float(r['y']), float(r['yaw'])]
                      for r in csv.DictReader(open(imp / 'poses.csv'))])
        for im in man['images']:
            t = im['t']
            rec = {'run_id': run, 't': t, 'path': im['path']}
            j = int(np.searchsorted(drone[:, 0], t))
            rec['pose_dt_next_s'] = float(drone[j, 0] - t) if j < len(drone) else None
            rec['pose_dt_prev_s'] = float(t - drone[j - 1, 0]) if j > 0 else None
            _, q = hi.interpolate_ned_pose(drone, t, a.gap)
            rec['tilt_deg'] = hi.tilt_deg_of(q)
            R = hi.quat_wxyz_to_matrix(q)
            fwd = R[:, 0]
            rec['pitch_deg'] = math.degrees(math.asin(max(-1, min(1, -fwd[2]))))   # + nose up
            Hs = {}
            for v in VARIANTS:
                Hs[v], gz = projection(v, drone, husky, t, intr, a.gap)
                if v == 'tilt_track':
                    rec['ground_z_up_m'] = -gz
            Hm = np.array(im['world_to_pixel'])        # manifest (level) -> pixel discrepancy at 5 image points
            dev = max(math.hypot(*(np.array(pix(Hs['level_plane'], *to_ground(Hm, cu, cv))) - (cu, cv)))
                      for cu, cv in ((640, 640), (100, 100), (1180, 100), (100, 1180), (1180, 1180)))
            max_level_dev = max(max_level_dev, dev)
            if not (P[0, 0] <= t <= P[-1, 0]):
                rec['detected'] = None; frames.append(rec); continue
            pe, pn = float(np.interp(t, P[:, 0], P[:, 1])), float(np.interp(t, P[:, 0], P[:, 2]))
            yaw = float(np.interp(t, P[:, 0], np.unwrap(P[:, 3])))
            det = detect_bumper(im['path'])
            rec['detected'] = det is not None
            if det is None:
                frames.append(rec); continue
            u, v_, npx = det
            rec['bumper_px'] = [u, v_, npx]
            for v in VARIANTS:
                ge, gn = to_ground(Hs[v], u, v_)
                de, dn = ge - pe, gn - pn
                pu, pv = pix(Hs[v], pe, pn)
                rec[v] = {'err_m': float(math.hypot(de, dn)),
                          'along_m': float(de * math.cos(yaw) + dn * math.sin(yaw)),
                          'lateral_m': float(-de * math.sin(yaw) + dn * math.cos(yaw)),
                          'pixel_err': float(math.hypot(pu - u, pv - v_))}
            scan = {}
            for d in DELTAS:
                try:
                    H, _ = projection('tilt_track', drone, husky, t + d, intr, a.gap)
                except ValueError:
                    continue
                ge, gn = to_ground(H, u, v_)
                scan[str(d)] = float(math.hypot(ge - pe, gn - pn))
            rec['delta_scan_tilt_track'] = scan
            scan = {}
            for d in DELTAS:                    # attitude only shifted (position at the image time)
                try:
                    H, _ = projection('tilt_track', drone, husky, t, intr, a.gap, t_att=t + d)
                except ValueError:
                    continue
                ge, gn = to_ground(H, u, v_)
                scan[str(d)] = float(math.hypot(ge - pe, gn - pn))
            rec['delta_scan_attitude_only'] = scan
            # the nearest logged row (no interpolation), ~0.24 s after the image
            k = int(np.argmin(np.abs(drone[:, 0] - t)))
            try:
                H, _ = projection('tilt_track', drone, husky, float(drone[k, 0]), intr, a.gap)
                ge, gn = to_ground(H, u, v_)
                rec['tilt_track_nearest_row_err_m'] = float(math.hypot(ge - pe, gn - pn))
            except ValueError:
                pass
            frames.append(rec)
    # patch-source frames (best view of each sample) -> per-sample view of the same numbers
    by_key = {(f['run_id'], round(f['t'], 6)): f for f in frames}
    per_sample = []
    for s in data['samples']:
        f = by_key.get((s['run_id'], round(s['image_time_mapped'], 6)))
        if f is None:
            raise SystemExit(f'no frame for {s["patch_id"]}')
        per_sample.append(f)

    def summ(recs, v, detector_fail_m=5.0):
        ok = [r for r in recs if r.get('detected')]
        good = [r for r in ok if min(r[w]['err_m'] for w in VARIANTS) <= detector_fail_m]
        e = np.array([r[v]['err_m'] for r in good])
        al = np.array([r[v]['along_m'] for r in good]); la = np.array([r[v]['lateral_m'] for r in good])
        if not e.size:
            return {'n': 0}
        return {'n': int(e.size), 'n_detector_fail_gt5m_all_variants': len(ok) - len(good),
                'median': float(np.median(e)), 'p90': float(np.percentile(e, 90)),
                'p95': float(np.percentile(e, 95)), 'max': float(e.max()), 'mean': float(e.mean()),
                'frac_gt_1m': float(np.mean(e > 1)), 'frac_gt_2m': float(np.mean(e > 2)),
                'along_mean_m': float(al.mean()), 'lateral_mean_m': float(la.mean()),
                'along_sd_m': float(al.std()), 'lateral_sd_m': float(la.std()),
                'pixel_err_median': float(np.median([r[v]['pixel_err'] for r in good]))}

    det = [f for f in frames if f.get('detected')]
    hi_tilt = [f for f in det if f['tilt_deg'] > 3.0]
    lo_tilt = [f for f in det if f['tilt_deg'] <= 1.0]
    summary = {'dataset': a.name, 'n_frames': len(frames), 'n_detected': len(det),
               'max_px_dev_level_plane_vs_manifest': max_level_dev,
               'all_frames': {v: summ(det, v) for v in VARIANTS},
               'patch_source_frames_per_sample': {v: summ(per_sample, v) for v in VARIANTS},
               'tilt_gt_3deg': {v: summ(hi_tilt, v) for v in VARIANTS},
               'tilt_le_1deg': {v: summ(lo_tilt, v) for v in VARIANTS},
               'tilt_deg': {'median': float(np.median([f['tilt_deg'] for f in frames])),
                            'p90': float(np.percentile([f['tilt_deg'] for f in frames], 90)),
                            'max': float(max(f['tilt_deg'] for f in frames))},
               'pose_dt_next_s': {'median': float(np.median([f['pose_dt_next_s'] for f in frames if f['pose_dt_next_s'] is not None])),
                                  'min': float(min(f['pose_dt_next_s'] for f in frames if f['pose_dt_next_s'] is not None)),
                                  'max': float(max(f['pose_dt_next_s'] for f in frames if f['pose_dt_next_s'] is not None))},
               'pose_dt_prev_s': {'median': float(np.median([f['pose_dt_prev_s'] for f in frames if f['pose_dt_prev_s'] is not None]))}}
    # time-offset scan: median error per delta over frames that have every delta and a non-failed detection
    good = [f for f in det if min(f[w]['err_m'] for w in VARIANTS) <= 5.0
            and all(str(d) in f['delta_scan_tilt_track'] for d in DELTAS)]
    summary['delta_scan_tilt_track'] = {
        'n_frames': len(good),
        'median_err_m': {str(d): float(np.median([f['delta_scan_tilt_track'][str(d)] for f in good])) for d in DELTAS}
        if good else {}}
    good2 = [f for f in det if min(f[w]['err_m'] for w in VARIANTS) <= 5.0
             and all(str(d) in f['delta_scan_attitude_only'] for d in DELTAS)]
    summary['delta_scan_attitude_only'] = {
        'n_frames': len(good2),
        'median_err_m': {str(d): float(np.median([f['delta_scan_attitude_only'][str(d)] for f in good2])) for d in DELTAS}
        if good2 else {}}
    nr = [f['tilt_track_nearest_row_err_m'] for f in det if 'tilt_track_nearest_row_err_m' in f
          and min(f[w]['err_m'] for w in VARIANTS) <= 5.0]
    summary['tilt_track_nearest_row'] = {'n': len(nr), 'median': float(np.median(nr)), 'p90': float(np.percentile(nr, 90)),
                                         'p95': float(np.percentile(nr, 95)), 'max': float(np.max(nr))} if nr else {}
    a.out.mkdir(parents=True, exist_ok=True)
    out = a.out / f'tiltcheck_{a.name}.json'
    out.write_text(json.dumps({'summary': summary, 'frames': frames}, indent=1))
    s = summary
    print(a.name, 'frames', s['n_frames'], 'detected', s['n_detected'], 'level-vs-manifest max px dev', f"{max_level_dev:.3f}")
    for key in ('all_frames', 'patch_source_frames_per_sample', 'tilt_gt_3deg', 'tilt_le_1deg'):
        print(' ', key, '  '.join(f"{v}: n={s[key][v].get('n')} med={s[key][v].get('median', float('nan')):.2f} "
                                  f"p95={s[key][v].get('p95', float('nan')):.2f}" for v in VARIANTS))
    print('  delta scan (tilt_track, median m):', {d: round(e, 2) for d, e in s['delta_scan_tilt_track']['median_err_m'].items()})
    print('  delta scan (attitude only):', {d: round(e, 2) for d, e in s['delta_scan_attitude_only']['median_err_m'].items()})
    print('  tilt_track at nearest pose row:', s['tilt_track_nearest_row'])
    for key in ('all_frames',):
        print('  along/lateral mean:', {v: (round(s[key][v]['along_mean_m'], 2), round(s[key][v]['lateral_mean_m'], 2)) for v in VARIANTS})
    print('wrote', out)


if __name__ == '__main__':
    raise SystemExit(main())
